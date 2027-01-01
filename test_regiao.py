import unittest

from analysis.linhas import Linha
from analysis.regiao import MarcacoesM1, selecionar_regiao
from analysis.zones import Zona, zonas
from models.candle import Candle


def serie():
    ys = [104,130,140,130,120]*6 + [80,55,85]
    b = [Candle((16*i,y-4,12,20),y,12,True) for i,y in enumerate(ys)]
    b[30] = Candle((480,78,12,56),80,51,True)
    return b


def leitura(b, preco, tendencia="ALTA"):
    candidatas, rompidas = [], []
    zonas(b, rompidas=rompidas, respeitadas=candidatas)
    return selecionar_regiao(b, tendencia, candidatas, (), rompidas, 540, preco)


class TestRegiao(unittest.TestCase):
    def test_intravela_preserva_quatro_referencias(self):
        b = serie()[:30]
        for tipo in ("SUPORTE", "RESISTÊNCIA", "LTA", "LTB"):
            piso = tipo in ("SUPORTE", "LTA")
            lado = 1 if piso else -1
            linhas, faixas = (), []
            if tipo in ("LTA", "LTB"):
                linhas = (Linha(tipo, ((200,100+30*lado),(300,100+20*lado),(400,100+10*lado))),)
            else:
                faixas = [Zona(not piso,0,470,99,101,[6,86,166],[30,30])]
            memoria = MarcacoesM1(b,500,linhas,faixas,faixas)
            for preco in (100-5*lado,100+40*lado,None,100-3*lado):
                ativo = (500,preco,12) if preco is not None else None
                escala = memoria.escala_atual(b,ativo)
                l,z,r = memoria.projetar(escala,ativo,"LATERAL")
                self.assertEqual((l,z,r.tipo,r.y),(linhas,faixas,tipo,100))
            self.assertIsNone(memoria.escala_atual(b,(516,100,12)))

    def test_reescala_sem_mudar_nivel(self):
        b = serie()[:30]
        z = Zona(False,0,470,99,101,[6,86,166],[30,30])
        memoria = MarcacoesM1(b,500,(),[z],[z])
        novo = [Candle((x+2,2*y+10,w,2*h-1),2*c.fechamento+10,23,True)
                for c in b for x,y,w,h in [c.caixa]]
        ativo = (502,208,12)
        escala = memoria.escala_atual(novo,ativo)
        _,zonas_atuais,r = memoria.projetar(escala,ativo,"ALTA")
        self.assertEqual((zonas_atuais[0].topo, r.y),(208,210))
        self.assertEqual(z.topo,99)

    def limites(self, indices, resistencia=False):
        b = []
        for i in range(30):
            base = indices.get(i, 75 if i%2 else 65)
            alta = i != 27
            fim = base-9 if alta else base
            # Os pavios chegam à mesma altura mesmo sem contato do corpo.
            y = base-12
            if resistencia:
                b.append(Candle((16*i,95,12,106-y),200-fim,10,not alta))
            else:
                b.append(Candle((16*i,y,12,106-y),fim,10,alta))
        return [z for z in zonas(b, por_corpos=True)
                if z.resistencia == resistencia and z.topo <= 100 <= z.base]

    def test_abertura_fechamento_e_dois_intermediarios(self):
        for resistencia in (True, False):
            faixas = self.limites({21:99,24:100,27:101}, resistencia)
            self.assertEqual(len(faixas), 1)
            self.assertEqual(faixas[0].contatos, [342,390,438])

    def test_um_intermediario_nao_confirma_horizontal(self):
        for resistencia in (True, False):
            self.assertFalse(self.limites({25:99,27:100,29:101}, resistencia))
            self.assertFalse(self.limites({21:100,24:100,26:100}, resistencia))

    def test_pavios_adjacentes_e_quebra(self):
        for pontos in ({}, {25:100,27:100}, {25:100,26:100,27:100},
                       {19:100,22:100,25:100,27:105}):
            for resistencia in (True, False):
                self.assertFalse(self.limites(pontos, resistencia))

    def test_horizontal_apos_fechamento(self):
        for resistencia in (False, True):
            b = serie()[:30]
            if not resistencia:
                b = [Candle((x,301-y-h,w,h),300-c.fechamento,12,False)
                     for c in b for x,y,w,h in [c.caixa]]
            for rompe in (False, True):
                fim = 85 if rompe else 110
                fechamento = fim if resistencia else 300-fim
                vela = Candle((480,80 if resistencia else 165,12,56),
                              fechamento,15,resistencia)
                faixas = zonas(b+[vela],por_corpos=True)
                alvo = 104 if resistencia else 196
                self.assertEqual(any(z.resistencia == resistencia and z.topo <= alvo <= z.base
                                     for z in faixas), not rompe)

    def test_rrc_ambos_sentidos(self):
        b = serie()
        b.append(Candle((528,61,12,20),65,12,True))
        self.assertEqual(leitura(b,98).tipo, "RRC")
        espelho = [Candle((x,301-y-h,w,h),300-c.fechamento,c.altura_corpo,False)
                   for c in b for x,y,w,h in [c.caixa]]
        self.assertEqual(leitura(espelho,202,"BAIXA").tipo, "RRC")

    def test_rrc_exige_oscilacao_fora_da_faixa(self):
        b = serie()
        for trecho in (b[:32], b):
            self.assertIsNone(leitura(trecho,98))
        b.append(Candle((528,61,12,20),65,12,True))
        self.assertIsNone(leitura(b,85))
        b[32] = Candle((512,89,12,20),93,12,True)
        self.assertIsNone(leitura(b,98))

    def test_rrc_reteste_durante_m1_e_reescala(self):
        b = serie() + [Candle((528,61,12,20),65,12,True)]
        rompidas = []
        zonas(b, rompidas=rompidas)
        memoria = MarcacoesM1(b,550,(),[],[],rompidas=tuple(rompidas))
        for preco, esperado in ((65,None),(98,"RRC"),(65,None),(105,None)):
            regiao = memoria.projetar((2,2,10),(552,2*preco+10,12),"ALTA")[2]
            self.assertEqual(getattr(regiao,"tipo",None), esperado)

    def test_sem_continuacao_ou_sem_retorno(self):
        b = serie()
        self.assertIsNone(leitura(b[:31],98))
        self.assertIsNone(leitura(b[:32],55))
        b[31] = Candle((496,78,12,20),82,12,True)
        self.assertIsNone(leitura(b,98))

    def test_segundo_corte_invalida(self):
        b = serie()
        b.append(Candle((528,61,12,20),65,12,True))
        self.assertEqual(leitura(b,98).tipo, "RRC")
        b.append(Candle((544,80,12,40),115,31,False))
        self.assertIsNone(leitura(b,98))

    def test_regiao_fraca(self):
        b = serie()
        b.append(Candle((528,61,12,20),65,12,True))
        for i in range(30):
            if i%5:
                b[i] = Candle((16*i,106,12,20),110,12,True)
        self.assertNotEqual(getattr(leitura(b,98),"tipo",None),"RRC")

    def test_distancia_e_bloqueios(self):
        b = serie()[:30]
        faixas = [Zona(False,0,400,120,125,[6,86,166],[30,30]),
                  Zona(True,0,400,90,95,[6,86,166],[30,30])]
        for preco, esperado in [(115,"SUPORTE"),(100,"RESISTÊNCIA")]:
            self.assertEqual(selecionar_regiao(b,"LATERAL",faixas,[],[],500,preco).tipo, esperado)
        for tipo,ys in [("LTA",(132,122,112)),("LTB",(68,78,88))]:
            linha = Linha(tipo,tuple(zip((200,300,400),ys)))
            self.assertEqual(selecionar_regiao(b,"ALTA",faixas,[linha],[],500,100).tipo,tipo)
        for estado in (None,"INDEFINIDA","TRANSIÇÃO","SEM DADOS"):
            self.assertIsNone(selecionar_regiao(b,estado,faixas,[],[],500,100))
