"""Servicios de negocio que agregan datos, validan cálculos y preparan métricas y pactos."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations
from pathlib import Path

from dominio import (
    Circunscripcion,
    ComunidadAutonoma,
    EleccionCongreso,
    Nacion,
    Partido,
    ResultadoPartido,
)


PARTY_COLOR_OVERRIDES = {
    "PSOE": "#C62828",
    "PP": "#1E5AA8",
    "VOX": "#3BAA35",
    "SUMAR": "#E64A8B",
    "PODEMOS": "#6A1B9A",
    "Cs": "#F57C00",
    "ERC": "#F4C20D",
    "JxCAT - JUNTS": "#4BA3F2",
    "B.N.G.": "#1D4ED8",
    "EH Bildu": "#2E7D32",
    "ESPAÑA VACIADA": "#7A7A7A",
    "EAJ-PNV": "#1F7A3D",
    "PACMA": "#7E57C2",
    "CCa": "#F2B705",
    "U.P.N.": "#B71C1C",
    "CpM": "#1E88E5",
}

IDEOLOGIA_IZQUIERDA = {
    "EH Bildu",
    "B.N.G.",
    "CUP-PR",
    "ERC",
    "MÁS PAÍS",
    "MAS PAIS",
    "PSOE",
    "PODEMOS",
    "PUEDE",
}

IDEOLOGIA_DERECHA = {
    "Cs",
    "PDeCAT-E-CiU",
    "FE de las JONS",
    "PP",
    "VOX",
}

IDEOLOGIA_CENTRO = {
    "SUMAR",
}

IDEOLOGIA_TERRITORIAL = {
    "EAJ-PNV",
    "CCa",
    "U.P.N.",
    "CpM",
    "JxCAT - JUNTS",
}

ETIQUETAS_IDEOLOGIA = {
    "izquierda": "Izquierda",
    "derecha": "Derecha",
    "centro": "Centro",
    "territorial": "Territorial",
}

COLORES_IDEOLOGIA = {
    "izquierda": "#C62828",
    "derecha": "#1E5AA8",
    "centro": "#576F95",
    "territorial": "#3A7D6B",
}


@dataclass
class ValidationIssue:
    """Representa ValidationIssue dentro del analizador electoral."""
    scope: str
    message: str


@dataclass
class LastSeatAudit:
    """Representa LastSeatAudit dentro del analizador electoral."""
    circunscripcion: str
    ganador: ResultadoPartido | None
    aspirante: ResultadoPartido | None
    votos_para_cambio: int | None
    sorteo_necesario: bool = False


@dataclass
class CoalitionCombination:
    """Representa CoalitionCombination dentro del analizador electoral."""
    partidos: list[str]
    escanos: int
    diferencia: int
    tipo: str


class TerritoryAggregationService:
    """Representa TerritoryAggregationService dentro del analizador electoral."""
    def build(self, eleccion: EleccionCongreso) -> None:
        """Ejecuta build dentro de TerritoryAggregationService."""
        comunidades_por_nombre: dict[str, ComunidadAutonoma] = {}
        for circunscripcion in eleccion.circunscripciones:
            comunidad = comunidades_por_nombre.get(circunscripcion.comunidad_nombre)
            if comunidad is None:
                comunidad = ComunidadAutonoma(
                    nombre=circunscripcion.comunidad_nombre,
                    codigo=circunscripcion.comunidad_nombre[:3].upper(),
                )
                comunidades_por_nombre[circunscripcion.comunidad_nombre] = comunidad
                eleccion.nacion.agregar_comunidad(comunidad)
            comunidad.agregar_circunscripcion(circunscripcion)
            self._accumulate_territory(comunidad, circunscripcion)

        eleccion.nacion.resultados.clear()
        self._reset_totals(eleccion.nacion)
        for comunidad in eleccion.nacion.comunidades:
            self._accumulate_territory(eleccion.nacion, comunidad)
        eleccion.nacion.escanos = eleccion.nacion.total_diputados()

    def _reset_totals(self, territorio: Nacion) -> None:
        """Ejecuta reset totals dentro de TerritoryAggregationService."""
        territorio.poblacion = 0
        territorio.numero_mesas = 0
        territorio.censo_sin_cera = 0
        territorio.censo_cera = 0
        territorio.censo_total = 0
        territorio.votantes_cer = 0
        territorio.votantes_cera = 0
        territorio.votantes_total = 0
        territorio.votos_validos_oficiales = 0
        territorio.votos_candidaturas_oficiales = 0
        territorio.blancos = 0
        territorio.nulos = 0
        territorio.escanos = 0

    def _accumulate_territory(
        self,
        destino: ComunidadAutonoma | Nacion,
        origen: Circunscripcion | ComunidadAutonoma,
    ) -> None:
        """Ejecuta accumulate territory dentro de TerritoryAggregationService."""
        destino.poblacion += origen.poblacion
        destino.numero_mesas += origen.numero_mesas
        destino.censo_sin_cera += origen.censo_sin_cera
        destino.censo_cera += origen.censo_cera
        destino.censo_total += origen.censo_total
        destino.votantes_cer += origen.votantes_cer
        destino.votantes_cera += origen.votantes_cera
        destino.votantes_total += origen.votantes_total
        destino.votos_validos_oficiales += origen.votos_validos_oficiales
        destino.votos_candidaturas_oficiales += origen.votos_candidaturas_oficiales
        destino.blancos += origen.blancos
        destino.nulos += origen.nulos
        for resultado in origen.iter_resultados():
            existente = destino.resultados.get(resultado.partido.codigo)
            if existente is None:
                destino.resultados[resultado.partido.codigo] = ResultadoPartido(
                    partido=resultado.partido,
                    votos=resultado.votos,
                    diputados=resultado.diputados,
                )
            else:
                existente.votos += resultado.votos
                existente.diputados += resultado.diputados
        destino.escanos = destino.total_diputados()


class ConsistencyValidator:
    """Representa ConsistencyValidator dentro del analizador electoral."""
    def validate(self, eleccion: EleccionCongreso) -> list[ValidationIssue]:
        """Ejecuta validate dentro de ConsistencyValidator."""
        issues: list[ValidationIssue] = []
        for circunscripcion in eleccion.circunscripciones:
            issues.extend(self._validate_territory(circunscripcion))
        if eleccion.fila_espana_oraculo is not None:
            issues.extend(
                self._validate_spain_oracle(eleccion.nacion, eleccion.fila_espana_oraculo)
            )
        return issues

    def _validate_territory(self, territorio: Circunscripcion) -> list[ValidationIssue]:
        """Ejecuta validate territory dentro de ConsistencyValidator."""
        issues: list[ValidationIssue] = []
        if territorio.censo_sin_cera + territorio.censo_cera != territorio.censo_total:
            issues.append(
                ValidationIssue(
                    territorio.nombre,
                    "censo sin CERA + censo CERA != total censo",
                )
            )
        if territorio.votantes_cer + territorio.votantes_cera != territorio.votantes_total:
            issues.append(
                ValidationIssue(
                    territorio.nombre,
                    "votantes CER + votantes CERA != total votantes",
                )
            )
        if territorio.votos_candidaturas() + territorio.blancos != territorio.votos_validos_oficiales:
            issues.append(
                ValidationIssue(
                    territorio.nombre,
                    "votos candidaturas + blancos != votos válidos",
                )
            )
        if territorio.votos_validos_oficiales + territorio.nulos != territorio.votantes_total:
            issues.append(
                ValidationIssue(
                    territorio.nombre,
                    "votos válidos + nulos != total votantes",
                )
            )
        if territorio.votos_candidaturas() != territorio.votos_candidaturas_oficiales:
            issues.append(
                ValidationIssue(
                    territorio.nombre,
                    "suma de votos por partido != votos a candidaturas",
                )
            )
        return issues

    def _validate_spain_oracle(
        self,
        agregada: Nacion,
        oraculo: Nacion,
    ) -> list[ValidationIssue]:
        """Ejecuta validate spain oracle dentro de ConsistencyValidator."""
        issues: list[ValidationIssue] = []
        fields = [
            "poblacion",
            "numero_mesas",
            "censo_sin_cera",
            "censo_cera",
            "censo_total",
            "votantes_cer",
            "votantes_cera",
            "votantes_total",
            "votos_validos_oficiales",
            "votos_candidaturas_oficiales",
            "blancos",
            "nulos",
            "escanos",
        ]
        for field_name in fields:
            if getattr(agregada, field_name) != getattr(oraculo, field_name):
                issues.append(
                    ValidationIssue(
                        "España",
                        f"nación agregada difiere del oráculo en {field_name}",
                    )
                )
        for codigo, resultado in agregada.resultados.items():
            oraculo_resultado = oraculo.resultados.get(codigo)
            if oraculo_resultado is None:
                issues.append(ValidationIssue("España", f"falta {codigo} en fila oráculo"))
                continue
            if (
                resultado.votos != oraculo_resultado.votos
                or resultado.diputados != oraculo_resultado.diputados
            ):
                issues.append(
                    ValidationIssue(
                        "España",
                        f"resultado nacional no coincide para {codigo}",
                    )
                )
        return issues


class DhondtService:
    """Representa DhondtService dentro del analizador electoral."""
    def repartir(self, circunscripcion: Circunscripcion) -> dict[str, int]:
        """Ejecuta repartir dentro de DhondtService."""
        if circunscripcion.es_ceuta_o_melilla():
            ganador = circunscripcion.resultado_mas_votado()
            if ganador is None:
                return {}
            return {ganador.partido.codigo: 1}

        umbral = circunscripcion.votos_validos() * 0.03
        cocientes: list[tuple[float, int, str]] = []
        for resultado in circunscripcion.iter_resultados():
            if resultado.votos < umbral:
                continue
            divisor = 1
            while divisor <= circunscripcion.escanos:
                cociente = resultado.votos / divisor
                cocientes.append((cociente, resultado.votos, resultado.partido.codigo))
                divisor += 1
        cocientes.sort(key=lambda item: (item[0], item[1]), reverse=True)
        reparto: dict[str, int] = {}
        asignados = 0
        while asignados < circunscripcion.escanos and asignados < len(cocientes):
            _, _, codigo = cocientes[asignados]
            reparto[codigo] = reparto.get(codigo, 0) + 1
            asignados += 1
        return reparto

    def audit(self, circunscripcion: Circunscripcion) -> tuple[bool, dict[str, int]]:
        """Ejecuta audit dentro de DhondtService."""
        calculado = self.repartir(circunscripcion)
        oficial: dict[str, int] = {}
        for resultado in circunscripcion.iter_resultados():
            if resultado.diputados > 0:
                oficial[resultado.partido.codigo] = resultado.diputados
        return calculado == oficial, calculado

    def tabla_cocientes(self, circunscripcion: Circunscripcion) -> list[tuple[str, list[float]]]:
        """Ejecuta tabla cocientes dentro de DhondtService."""
        tabla: list[tuple[str, list[float]]] = []
        umbral = circunscripcion.votos_validos() * 0.03
        for resultado in sorted(circunscripcion.iter_resultados(), key=lambda item: item.votos, reverse=True):
            if not circunscripcion.es_ceuta_o_melilla() and resultado.votos < umbral:
                continue
            cocientes: list[float] = []
            divisor = 1
            while divisor <= max(1, circunscripcion.escanos):
                cocientes.append(round(resultado.votos / divisor, 2))
                divisor += 1
            tabla.append((resultado.partido.codigo, cocientes))
        return tabla

    def last_seat_audit(self, circunscripcion: Circunscripcion) -> LastSeatAudit:
        """Ejecuta last seat audit dentro de DhondtService."""
        if circunscripcion.es_ceuta_o_melilla():
            ganador = circunscripcion.resultado_mas_votado()
            aspirante = self._second_highest(circunscripcion)
            votos_para_cambio = None
            if ganador is not None and aspirante is not None:
                votos_para_cambio = ganador.votos - aspirante.votos + 1
            return LastSeatAudit(
                circunscripcion=circunscripcion.nombre,
                ganador=ganador,
                aspirante=aspirante,
                votos_para_cambio=votos_para_cambio,
            )

        umbral = circunscripcion.votos_validos() * 0.03
        cocientes: list[tuple[float, int, ResultadoPartido, int]] = []
        for resultado in circunscripcion.iter_resultados():
            if resultado.votos < umbral:
                continue
            divisor = 1
            while divisor <= circunscripcion.escanos:
                cocientes.append((resultado.votos / divisor, resultado.votos, resultado, divisor))
                divisor += 1
        cocientes.sort(key=lambda item: (item[0], item[1]), reverse=True)
        if len(cocientes) < circunscripcion.escanos or circunscripcion.escanos == 0:
            return LastSeatAudit(
                circunscripcion=circunscripcion.nombre,
                ganador=None,
                aspirante=None,
                votos_para_cambio=None,
            )

        ultima_entrada = cocientes[circunscripcion.escanos - 1]
        siguiente = cocientes[circunscripcion.escanos] if len(cocientes) > circunscripcion.escanos else None
        ganador = ultima_entrada[2]
        aspirante = siguiente[2] if siguiente is not None else None
        sorteo_necesario = False
        votos_para_cambio: int | None = None
        if siguiente is not None and aspirante is not None:
            if siguiente[0] == ultima_entrada[0] and siguiente[1] == ultima_entrada[1]:
                sorteo_necesario = True
                votos_para_cambio = 0
            else:
                divisor_aspirante = siguiente[3]
                votos_objetivo = int(ultima_entrada[0] * divisor_aspirante) + 1
                votos_para_cambio = max(votos_objetivo - aspirante.votos, 1)
        return LastSeatAudit(
            circunscripcion=circunscripcion.nombre,
            ganador=ganador,
            aspirante=aspirante,
            votos_para_cambio=votos_para_cambio,
            sorteo_necesario=sorteo_necesario,
        )

    def _second_highest(self, circunscripcion: Circunscripcion) -> ResultadoPartido | None:
        """Ejecuta second highest dentro de DhondtService."""
        ordered = list(circunscripcion.iter_resultados())
        ordered.sort(key=lambda item: item.votos, reverse=True)
        if len(ordered) < 2:
            return None
        return ordered[1]


class ElectionAnalyticsService:
    """Representa ElectionAnalyticsService dentro del analizador electoral."""
    def top_nulos(
        self,
        territorios: list[Circunscripcion | ComunidadAutonoma],
        limit: int = 10,
    ):
        """Ejecuta top nulos dentro de ElectionAnalyticsService."""
        ordered = sorted(territorios, key=lambda item: item.porcentaje_nulos(), reverse=True)
        return ordered[:limit]

    def top_blancos(
        self,
        territorios: list[Circunscripcion | ComunidadAutonoma],
        limit: int = 10,
    ):
        """Ejecuta top blancos dentro de ElectionAnalyticsService."""
        ordered = sorted(territorios, key=lambda item: item.porcentaje_blancos(), reverse=True)
        return ordered[:limit]

    def top_participacion_cera(
        self,
        territorios: list[Circunscripcion | ComunidadAutonoma],
        limit: int = 10,
    ):
        """Ejecuta top participacion cera dentro de ElectionAnalyticsService."""
        ordered = sorted(
            territorios,
            key=lambda item: item.porcentaje_participacion_cera(),
            reverse=True,
        )
        return ordered[:limit]

    def comunidades_mayor_cera_sobre_poblacion(
        self,
        eleccion: EleccionCongreso,
        limit: int = 10,
    ):
        """Ejecuta comunidades mayor cera sobre poblacion dentro de ElectionAnalyticsService."""
        comunidades = list(eleccion.nacion.comunidades)
        comunidades.sort(
            key=lambda item: 0.0 if item.poblacion <= 0 else item.censo_cera / item.poblacion,
            reverse=True,
        )
        return comunidades[:limit]

    def partidos_presentados_exactamente_en(
        self,
        eleccion: EleccionCongreso,
        n: int,
    ) -> list[Partido]:
        """Ejecuta partidos presentados exactamente en dentro de ElectionAnalyticsService."""
        partidos: list[Partido] = []
        for partido in eleccion.partidos.values():
            contador = 0
            for circunscripcion in eleccion.circunscripciones:
                resultado = circunscripcion.obtener_resultado(partido.codigo)
                if resultado is not None and resultado.votos > 0:
                    contador += 1
            if contador == n:
                partidos.append(partido)
        partidos.sort(key=lambda item: item.nombre)
        return partidos

    def territorios_de_partido(self, eleccion: EleccionCongreso, partido_codigo: str) -> list[str]:
        """Ejecuta territorios de partido dentro de ElectionAnalyticsService."""
        territorios: list[str] = []
        for circunscripcion in eleccion.circunscripciones:
            resultado = circunscripcion.obtener_resultado(partido_codigo)
            if resultado is not None and resultado.votos > 0:
                territorios.append(circunscripcion.nombre)
        return territorios

    def presencia_exacta_detallada(
        self,
        eleccion: EleccionCongreso,
        n: int,
    ) -> list[tuple[Partido, list[str]]]:
        """Ejecuta presencia exacta detallada dentro de ElectionAnalyticsService."""
        detalle: list[tuple[Partido, list[str]]] = []
        for partido in self.partidos_presentados_exactamente_en(eleccion, n):
            territorios = self.territorios_de_partido(eleccion, partido.codigo)
            detalle.append((partido, territorios))
        return detalle

    def partidos_escanos_baratos(
        self,
        eleccion: EleccionCongreso,
        limit: int = 10,
        reverse: bool = False,
    ):
        """Ejecuta partidos escanos baratos dentro de ElectionAnalyticsService."""
        resultados = list(eleccion.resultados_nacionales_por_partido().values())
        filtrados: list[ResultadoPartido] = []
        for resultado in resultados:
            if resultado.diputados > 0:
                filtrados.append(resultado)
        filtrados.sort(key=lambda item: item.votos_por_escano() or 0.0, reverse=reverse)
        return filtrados[:limit]

    def provincias_mas_baratas_por_ultimo_escano(
        self,
        eleccion: EleccionCongreso,
        dhondt_service: DhondtService,
        limit: int = 8,
    ) -> list[str]:
        """Ejecuta provincias mas baratas por ultimo escano dentro de ElectionAnalyticsService."""
        auditorias = self.circunscripciones_menor_coste_ultimo_escano(
            eleccion, dhondt_service, limit
        )
        nombres: list[str] = []
        for auditoria in auditorias:
            nombres.append(auditoria.circunscripcion)
        return nombres

    def circunscripciones_menor_coste_ultimo_escano(
        self,
        eleccion: EleccionCongreso,
        dhondt_service: DhondtService,
        limit: int = 10,
    ):
        """Ejecuta circunscripciones menor coste ultimo escano dentro de ElectionAnalyticsService."""
        auditorias: list[LastSeatAudit] = []
        for circunscripcion in eleccion.circunscripciones:
            auditoria = dhondt_service.last_seat_audit(circunscripcion)
            if auditoria.votos_para_cambio is not None:
                auditorias.append(auditoria)
        auditorias.sort(key=lambda item: item.votos_para_cambio or 10**9)
        return auditorias[:limit]

    def partido_mas_votado_sin_escano(
        self,
        eleccion: EleccionCongreso,
    ) -> tuple[Circunscripcion, ResultadoPartido] | None:
        """Ejecuta partido mas votado sin escano dentro de ElectionAnalyticsService."""
        mejor_circunscripcion: Circunscripcion | None = None
        mejor_resultado: ResultadoPartido | None = None
        for circunscripcion in eleccion.circunscripciones:
            candidato = circunscripcion.partido_mas_votado_sin_escano()
            if candidato is None:
                continue
            if mejor_resultado is None or candidato.votos > mejor_resultado.votos:
                mejor_circunscripcion = circunscripcion
                mejor_resultado = candidato
        if mejor_circunscripcion is None or mejor_resultado is None:
            return None
        return mejor_circunscripcion, mejor_resultado

    def parejas_menores_votos_positivos(
        self,
        eleccion: EleccionCongreso,
        n: int = 20,
    ):
        """Ejecuta parejas menores votos positivos dentro de ElectionAnalyticsService."""
        parejas: list[tuple[Circunscripcion, ResultadoPartido]] = []
        for circunscripcion in eleccion.circunscripciones:
            for resultado in circunscripcion.iter_resultados():
                if resultado.votos > 0:
                    parejas.append((circunscripcion, resultado))
        parejas.sort(key=lambda item: item[1].votos)
        return parejas[:n]


class PactometroService:
    """Representa PactometroService dentro del analizador electoral."""
    def ideologia_partido(self, codigo_partido: str) -> str:
        """Ejecuta ideologia partido dentro de PactometroService."""
        codigo_normalizado = codigo_partido.strip()
        if codigo_normalizado in IDEOLOGIA_IZQUIERDA:
            return "izquierda"
        if codigo_normalizado in IDEOLOGIA_DERECHA:
            return "derecha"
        if codigo_normalizado in IDEOLOGIA_CENTRO:
            return "centro"
        if codigo_normalizado in IDEOLOGIA_TERRITORIAL:
            return "territorial"
        return "territorial"

    def etiqueta_ideologia(self, codigo_partido: str) -> str:
        """Ejecuta etiqueta ideologia dentro de PactometroService."""
        return ETIQUETAS_IDEOLOGIA[self.ideologia_partido(codigo_partido)]

    def color_ideologia(self, codigo_partido: str) -> str:
        """Ejecuta color ideologia dentro de PactometroService."""
        return COLORES_IDEOLOGIA[self.ideologia_partido(codigo_partido)]

    def total_escanos(self, eleccion: EleccionCongreso, seleccion: list[str]) -> int:
        """Ejecuta total escanos dentro de PactometroService."""
        resultados = eleccion.resultados_nacionales_por_partido()
        total = 0
        for codigo in seleccion:
            resultado = resultados.get(codigo)
            if resultado is not None:
                total += resultado.diputados
        return total

    def coalition_status(self, total_escanos: int, mayoria: int) -> str:
        """Ejecuta coalition status dentro de PactometroService."""
        if total_escanos < mayoria:
            return "sin mayoría"
        if total_escanos == mayoria:
            return "mayoría alcanzada"
        if total_escanos <= mayoria + 15:
            return "mayoría holgada"
        return "mayoría muy holgada"

    def suggest(
        self,
        eleccion: EleccionCongreso,
        seleccion: list[str],
        mayoria: int,
        limit: int = 12,
    ) -> list[CoalitionCombination]:
        """Ejecuta suggest dentro de PactometroService."""
        resultados = eleccion.resultados_nacionales_por_partido()
        disponibles: list[tuple[str, int]] = []
        for codigo, resultado in resultados.items():
            if codigo not in seleccion and resultado.diputados > 0:
                disponibles.append((codigo, resultado.diputados))
        disponibles.sort(key=lambda item: item[1], reverse=True)

        base = self.total_escanos(eleccion, seleccion)
        combinaciones_encontradas: list[CoalitionCombination] = []
        max_extra = min(4, len(disponibles))
        for size in range(1, max_extra + 1):
            for combo in combinations(disponibles, size):
                codigos = list(seleccion)
                escanos = base
                for codigo, dip in combo:
                    codigos.append(codigo)
                    escanos += dip
                diferencia = escanos - mayoria
                if diferencia < 0:
                    tipo = "inviable"
                elif diferencia == 0:
                    tipo = "mínima ganadora"
                elif diferencia <= 10:
                    tipo = "ganadora"
                else:
                    tipo = "excedentaria"
                combinaciones_encontradas.append(
                    CoalitionCombination(
                        partidos=codigos,
                        escanos=escanos,
                        diferencia=diferencia,
                        tipo=tipo,
                    )
                )
        combinaciones_encontradas.sort(
            key=lambda item: (0 if item.diferencia >= 0 else 1, abs(item.diferencia), len(item.partidos))
        )
        return combinaciones_encontradas[:limit]


class ChartService:
    """Representa ChartService dentro del analizador electoral."""
    def pie_dataset(
        self,
        territorio: Circunscripcion | ComunidadAutonoma | Nacion,
        mode: str,
    ) -> list[dict[str, object]]:
        """Ejecuta pie dataset dentro de ChartService."""
        # Aquí se genera el dataset circular que consumen los gráficos de donut.
        entries: list[dict[str, object]] = []
        base_total = territorio.total_diputados() if mode == "escanos" else territorio.votos_candidaturas()
        for resultado in sorted(territorio.iter_resultados(), key=lambda item: item.votos, reverse=True):
            value = resultado.diputados if mode == "escanos" else resultado.votos
            if value <= 0:
                continue
            porcentaje = 0.0
            if base_total > 0:
                porcentaje = (value / base_total) * 100
            entries.append(
                {
                    "codigo": resultado.partido.codigo,
                    "nombre": resultado.partido.nombre,
                    "valor": value,
                    "votos": resultado.votos,
                    "escanos": resultado.diputados,
                    "color": resultado.partido.color,
                    "porcentaje": porcentaje,
                    "logo_path": resultado.partido.logo_path,
                }
            )
        return entries[:10]

    def bar_dataset(
        self,
        territorios: list[Circunscripcion | ComunidadAutonoma],
        metric: str,
    ) -> tuple[list[str], list[float], str]:
        """Ejecuta bar dataset dentro de ChartService."""
        # Aquí se genera el dataset lineal que consumen los gráficos de barras.
        labels: list[str] = []
        values: list[float] = []
        for territorio in territorios:
            labels.append(territorio.nombre)
            if metric == "nulos":
                values.append(territorio.porcentaje_nulos() * 100)
            elif metric == "blancos":
                values.append(territorio.porcentaje_blancos() * 100)
            elif metric == "cera":
                values.append(territorio.porcentaje_participacion_cera() * 100)
            else:
                values.append(territorio.porcentaje_participacion() * 100)
        return labels, values, metric


@lru_cache(maxsize=1)
def load_election_context(repo_root: str) -> dict:
    """Ejecuta load election context como parte del flujo principal del módulo."""
    from factoria import DescubridorLibroExcel, Factoria

    workbook_path = DescubridorLibroExcel().discover(repo_root)
    if workbook_path is None:
        raise FileNotFoundError(
            "No se encontró ningún workbook electoral válido en el repositorio."
        )
    repository = Factoria()
    election = repository.load(workbook_path)
    validator = ConsistencyValidator()
    dhondt = DhondtService()
    analytics = ElectionAnalyticsService()
    pactometro = PactometroService()
    chart_service = ChartService()
    validation_issues = validator.validate(election)
    return {
        "repo_root": str(Path(repo_root).resolve()),
        "workbook_path": workbook_path,
        "eleccion": election,
        "validator": validator,
        "dhondt": dhondt,
        "analytics": analytics,
        "pactometro": pactometro,
        "chart_service": chart_service,
        "validation_issues": validation_issues,
    }
