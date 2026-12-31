from datetime import datetime
from statistics import median
from typing import NamedTuple


class MedidasNormalizadas(NamedTuple):
    """Posições na vela de 0 (mínima) a 1 (máxima), medidas pelas bordas do corpo."""
    abertura: float
    fechamento: float
    corpo: float
    pavio_superior: float
    pavio_inferior: float
    altura_relativa: float | None


class OHLC(NamedTuple):
    """Preços estimados no quadro em que o candle fechado foi observado."""
    abertura: float
    maxima: float
    minima: float
    fechamento: float


class Candle(NamedTuple):
    """Uma observação visual. Y cresce para baixo e os limites são inclusivos."""

    caixa: tuple[int, int, int, int]  # x, y, largura e altura em pixels
    fechamento: int  # Y do fechamento ou da posição atual durante a formação
    altura_corpo: int
    alta: bool
    identificador: str | None = None  # Preenchido após localizar a coluna M1.
    horario_abertura: datetime | None = None
    horario_fechamento: datetime | None = None  # Ausente durante a formação.
    medidas: MedidasNormalizadas | None = None
    ohlc: OHLC | None = None

    def normalizar(self, anteriores: list["Candle"]) -> "Candle":
        # Apenas velas do mesmo quadro compartilham a escala vertical.
        alturas = [c.caixa[3] for c in anteriores[-20:] if c.caixa[3] > 0]
        relativa = self.caixa[3] / median(alturas) if alturas else None
        base = self.proporcao_pavio_inferior
        topo = 1 - self.proporcao_pavio_superior
        abertura, fechamento = (base, topo) if self.alta else (topo, base)
        return self._replace(medidas=MedidasNormalizadas(
            abertura, fechamento, self.proporcao_corpo,
            self.proporcao_pavio_superior, base, relativa))

    @property
    def direcao(self) -> str:
        return "alta" if self.alta else "baixa"

    @property
    def maxima(self) -> int:
        return self.caixa[1]

    @property
    def minima(self) -> int:
        return self.maxima + self.caixa[3] - 1

    @property
    def topo_corpo(self) -> int:
        return self.fechamento if self.alta else self.fechamento - self.altura_corpo + 1

    @property
    def base_corpo(self) -> int:
        return self.topo_corpo + self.altura_corpo - 1

    @property
    def abertura(self) -> int:
        return self.base_corpo if self.alta else self.topo_corpo

    @property
    def pavio_superior(self) -> int:
        return self.topo_corpo - self.maxima

    @property
    def pavio_inferior(self) -> int:
        return self.minima - self.base_corpo

    @property
    def proporcao_corpo(self) -> float:
        return self.altura_corpo / self.caixa[3]

    @property
    def proporcao_pavio_superior(self) -> float:
        return self.pavio_superior / self.caixa[3]

    @property
    def proporcao_pavio_inferior(self) -> float:
        return self.pavio_inferior / self.caixa[3]
