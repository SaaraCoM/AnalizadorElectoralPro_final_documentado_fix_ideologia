"""Modelos de dominio que representan partidos, territorios y la elección agregada."""

from __future__ import annotations

from abc import ABC
from dataclasses import dataclass, field
from typing import Iterable


SPECIAL_SINGLE_SEAT_DISTRICTS = {"Ceuta", "Melilla"}


@dataclass(frozen=True)
class Partido:
    """Representa Partido dentro del analizador electoral."""
    codigo: str
    nombre: str
    color: str = "#576F95"
    logo_path: str | None = None


@dataclass
class ResultadoPartido:
    """Representa ResultadoPartido dentro del analizador electoral."""
    partido: Partido
    votos: int
    diputados: int = 0

    def tiene_representacion(self) -> bool:
        """Ejecuta tiene representacion dentro de ResultadoPartido."""
        return self.diputados > 0

    def votos_por_escano(self) -> float | None:
        """Ejecuta votos por escano dentro de ResultadoPartido."""
        if self.diputados <= 0:
            return None
        return self.votos / self.diputados


@dataclass
class TerritorioElectoral(ABC):
    """Representa TerritorioElectoral dentro del analizador electoral."""
    nombre: str
    codigo: str = ""
    poblacion: int = 0
    numero_mesas: int = 0
    censo_sin_cera: int = 0
    censo_cera: int = 0
    censo_total: int = 0
    votantes_cer: int = 0
    votantes_cera: int = 0
    votantes_total: int = 0
    votos_validos_oficiales: int = 0
    votos_candidaturas_oficiales: int = 0
    blancos: int = 0
    nulos: int = 0
    escanos: int = 0
    resultados: dict[str, ResultadoPartido] = field(default_factory=dict)

    def agregar_resultado(self, resultado: ResultadoPartido) -> None:
        """Ejecuta agregar resultado dentro de TerritorioElectoral."""
        self.resultados[resultado.partido.codigo] = resultado

    def obtener_resultado(self, partido_codigo: str) -> ResultadoPartido | None:
        """Ejecuta obtener resultado dentro de TerritorioElectoral."""
        return self.resultados.get(partido_codigo)

    def iter_resultados(self) -> Iterable[ResultadoPartido]:
        """Ejecuta iter resultados dentro de TerritorioElectoral."""
        return self.resultados.values()

    def votos_candidaturas(self) -> int:
        """Ejecuta votos candidaturas dentro de TerritorioElectoral."""
        total = 0
        for resultado in self.resultados.values():
            total += resultado.votos
        return total

    def votos_validos(self) -> int:
        """Ejecuta votos validos dentro de TerritorioElectoral."""
        return self.votos_candidaturas() + self.blancos

    def porcentaje_nulos(self) -> float:
        """Ejecuta porcentaje nulos dentro de TerritorioElectoral."""
        if self.votantes_total <= 0:
            return 0.0
        return self.nulos / self.votantes_total

    def porcentaje_blancos(self) -> float:
        """Ejecuta porcentaje blancos dentro de TerritorioElectoral."""
        if self.votantes_total <= 0:
            return 0.0
        return self.blancos / self.votantes_total

    def porcentaje_participacion(self) -> float:
        """Ejecuta porcentaje participacion dentro de TerritorioElectoral."""
        if self.censo_total <= 0:
            return 0.0
        return self.votantes_total / self.censo_total

    def porcentaje_participacion_cera(self) -> float:
        """Ejecuta porcentaje participacion cera dentro de TerritorioElectoral."""
        if self.censo_cera <= 0:
            return 0.0
        return self.votantes_cera / self.censo_cera

    def total_diputados(self) -> int:
        """Ejecuta total diputados dentro de TerritorioElectoral."""
        total = 0
        for resultado in self.resultados.values():
            total += resultado.diputados
        return total

    def resultado_mas_votado(self) -> ResultadoPartido | None:
        """Ejecuta resultado mas votado dentro de TerritorioElectoral."""
        mejor: ResultadoPartido | None = None
        for resultado in self.resultados.values():
            if mejor is None or resultado.votos > mejor.votos:
                mejor = resultado
        return mejor

    def partido_mas_votado_sin_escano(self) -> ResultadoPartido | None:
        """Ejecuta partido mas votado sin escano dentro de TerritorioElectoral."""
        mejor: ResultadoPartido | None = None
        for resultado in self.resultados.values():
            if resultado.diputados > 0:
                continue
            if mejor is None or resultado.votos > mejor.votos:
                mejor = resultado
        return mejor


@dataclass
class Circunscripcion(TerritorioElectoral):
    """Representa Circunscripcion dentro del analizador electoral."""
    comunidad_nombre: str = ""

    def es_ceuta_o_melilla(self) -> bool:
        """Ejecuta es ceuta o melilla dentro de Circunscripcion."""
        return self.nombre in SPECIAL_SINGLE_SEAT_DISTRICTS


@dataclass
class ComunidadAutonoma(TerritorioElectoral):
    """Representa ComunidadAutonoma dentro del analizador electoral."""
    circunscripciones: list[Circunscripcion] = field(default_factory=list)

    def agregar_circunscripcion(self, circunscripcion: Circunscripcion) -> None:
        """Ejecuta agregar circunscripcion dentro de ComunidadAutonoma."""
        self.circunscripciones.append(circunscripcion)


@dataclass
class Nacion(TerritorioElectoral):
    """Representa Nacion dentro del analizador electoral."""
    comunidades: list[ComunidadAutonoma] = field(default_factory=list)

    def agregar_comunidad(self, comunidad: ComunidadAutonoma) -> None:
        """Ejecuta agregar comunidad dentro de Nacion."""
        self.comunidades.append(comunidad)


@dataclass
class EleccionCongreso:
    """Representa EleccionCongreso dentro del analizador electoral."""
    nacion: Nacion
    partidos: dict[str, Partido] = field(default_factory=dict)
    circunscripciones: list[Circunscripcion] = field(default_factory=list)
    fila_espana_oraculo: Nacion | None = None

    def registrar_partido(self, partido: Partido) -> None:
        """Ejecuta registrar partido dentro de EleccionCongreso."""
        self.partidos[partido.codigo] = partido

    def agregar_circunscripcion(self, circunscripcion: Circunscripcion) -> None:
        """Ejecuta agregar circunscripcion dentro de EleccionCongreso."""
        self.circunscripciones.append(circunscripcion)

    def buscar_circunscripcion(self, nombre: str) -> Circunscripcion | None:
        """Ejecuta buscar circunscripcion dentro de EleccionCongreso."""
        for circunscripcion in self.circunscripciones:
            if circunscripcion.nombre == nombre:
                return circunscripcion
        return None

    def resultados_nacionales_por_partido(self) -> dict[str, ResultadoPartido]:
        """Ejecuta resultados nacionales por partido dentro de EleccionCongreso."""
        acumulados: dict[str, ResultadoPartido] = {}
        for comunidad in self.nacion.comunidades:
            for resultado in comunidad.resultados.values():
                existente = acumulados.get(resultado.partido.codigo)
                if existente is None:
                    acumulados[resultado.partido.codigo] = ResultadoPartido(
                        partido=resultado.partido,
                        votos=resultado.votos,
                        diputados=resultado.diputados,
                    )
                else:
                    existente.votos += resultado.votos
                    existente.diputados += resultado.diputados
        return acumulados

    def total_circunscripciones_reales(self) -> int:
        """Ejecuta total circunscripciones reales dentro de EleccionCongreso."""
        return len(self.circunscripciones)
