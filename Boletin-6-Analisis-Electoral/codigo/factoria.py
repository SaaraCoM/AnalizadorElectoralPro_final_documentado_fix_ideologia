"""Lectura del Excel electoral y transformación de filas en objetos de dominio listos para usarse."""

from __future__ import annotations

from pathlib import Path

from openpyxl import load_workbook

from dominio import Circunscripcion, EleccionCongreso, Nacion, Partido, ResultadoPartido
from servicios import PARTY_COLOR_OVERRIDES, TerritoryAggregationService


GENERAL_COLUMNS = 15
PARTY_PAIR_SIZE = 2
EXPECTED_PARTIES = 59
EXPECTED_TOTAL_COLUMNS = GENERAL_COLUMNS + EXPECTED_PARTIES * PARTY_PAIR_SIZE
HEADER_ROW_NAMES = 4
HEADER_ROW_CODES = 5
HEADER_ROW_STRUCTURE = 6
DATA_START_ROW = 7
SHEET_NAME = "Circunscripciones"


class DescubridorLibroExcel:
    """Representa DescubridorLibroExcel dentro del analizador electoral."""
    def discover(self, repo_root: str) -> str | None:
        """Ejecuta discover dentro de DescubridorLibroExcel."""
        candidatos_validos: list[str] = []
        for path in Path(repo_root).rglob("*.xlsx"):
            if path.name.startswith("~$"):
                continue
            if self._is_valid(path):
                candidatos_validos.append(str(path))
        if not candidatos_validos:
            return None
        if len(candidatos_validos) > 1:
            candidatos_validos.sort()
            raise RuntimeError(
                "Se encontraron varios workbooks válidos: " + ", ".join(candidatos_validos)
            )
        return candidatos_validos[0]

    def _is_valid(self, path: Path) -> bool:
        """Ejecuta is valid dentro de DescubridorLibroExcel."""
        workbook = load_workbook(path, read_only=True, data_only=True)
        try:
            if SHEET_NAME not in workbook.sheetnames:
                return False
            sheet = workbook[SHEET_NAME]
            if sheet.max_column != EXPECTED_TOTAL_COLUMNS:
                return False
            if sheet.cell(HEADER_ROW_STRUCTURE, 1).value != "Nombre de Comunidad":
                return False
            for column_index in range(
                GENERAL_COLUMNS + 1,
                EXPECTED_TOTAL_COLUMNS + 1,
                PARTY_PAIR_SIZE,
            ):
                votos_header = sheet.cell(HEADER_ROW_STRUCTURE, column_index).value
                diputados_header = sheet.cell(HEADER_ROW_STRUCTURE, column_index + 1).value
                if votos_header != "Votos" or diputados_header != "Diputados":
                    return False
            return True
        finally:
            workbook.close()


class Factoria:
    """Representa Factoria dentro del analizador electoral."""
    def __init__(self) -> None:
        """Ejecuta init dentro de Factoria."""
        self.aggregation_service = TerritoryAggregationService()

    def load(self, workbook_path: str) -> EleccionCongreso:
        """Ejecuta load dentro de Factoria."""
        # Aquí se abre el Excel oficial en modo lectura para transformarlo en objetos de dominio.
        workbook = load_workbook(workbook_path, read_only=True, data_only=True)
        try:
            sheet = workbook[SHEET_NAME]
            # Aquí se construye el catálogo de partidos a partir de las columnas del libro.
            partidos = self._read_parties(sheet)
            nacion = Nacion(nombre="España", codigo="ES", escanos=350)
            eleccion = EleccionCongreso(nacion=nacion)
            for partido in partidos.values():
                eleccion.registrar_partido(partido)

            for row in sheet.iter_rows(
                min_row=DATA_START_ROW,
                max_row=sheet.max_row,
                values_only=True,
            ):
                provincia = self._to_text(row[2])
                if not provincia:
                    continue
                territorio = self._build_territory_row(row, partidos)
                if territorio.nombre == "España":
                    eleccion.fila_espana_oraculo = self._to_nacion_oracle(territorio)
                    continue
                eleccion.agregar_circunscripcion(territorio)

            self.aggregation_service.build(eleccion)
            return eleccion
        finally:
            workbook.close()

    def _read_parties(self, sheet) -> dict[str, Partido]:
        """Ejecuta read parties dentro de Factoria."""
        partidos: dict[str, Partido] = {}
        color_cycle = [
            "#576F95",
            "#1090B4",
            "#FABD00",
            "#AD1519",
            "#DDD0B1",
            "#7C6A4A",
            "#4F6D7A",
            "#7D4E57",
            "#43A047",
            "#8E24AA",
            "#FB8C00",
        ]
        color_index = 0
        assets_root = Path(__file__).resolve().parent.parent / "assets" / "logos"
        column_index = GENERAL_COLUMNS + 1
        while column_index <= sheet.max_column:
            nombre = self._to_text(sheet.cell(HEADER_ROW_NAMES, column_index).value)
            codigo = self._to_text(sheet.cell(HEADER_ROW_CODES, column_index).value)
            if codigo:
                color = PARTY_COLOR_OVERRIDES.get(codigo)
                if color is None:
                    color = color_cycle[color_index % len(color_cycle)]
                logo_filename = f"{self._slugify(codigo)}.png"
                logo_path = assets_root / logo_filename
                partidos[codigo] = Partido(
                    codigo=codigo,
                    nombre=nombre or codigo,
                    color=color,
                    logo_path=str(logo_path) if logo_path.exists() else None,
                )
                color_index += 1
            column_index += PARTY_PAIR_SIZE
        return partidos

    def _to_nacion_oracle(self, territorio: Circunscripcion) -> Nacion:
        """Ejecuta to nacion oracle dentro de Factoria."""
        nacion = Nacion(
            nombre=territorio.nombre,
            codigo=territorio.codigo,
            poblacion=territorio.poblacion,
            numero_mesas=territorio.numero_mesas,
            censo_sin_cera=territorio.censo_sin_cera,
            censo_cera=territorio.censo_cera,
            censo_total=territorio.censo_total,
            votantes_cer=territorio.votantes_cer,
            votantes_cera=territorio.votantes_cera,
            votantes_total=territorio.votantes_total,
            votos_validos_oficiales=territorio.votos_validos_oficiales,
            votos_candidaturas_oficiales=territorio.votos_candidaturas_oficiales,
            blancos=territorio.blancos,
            nulos=territorio.nulos,
            escanos=territorio.escanos,
        )
        for resultado in territorio.iter_resultados():
            nacion.agregar_resultado(
                ResultadoPartido(resultado.partido, resultado.votos, resultado.diputados)
            )
        return nacion

    def _build_territory_row(
        self,
        row: tuple,
        partidos: dict[str, Partido],
    ) -> Circunscripcion:
        """Ejecuta build territory row dentro de Factoria."""
        nombre_comunidad = self._to_text(row[0])
        codigo = self._to_text(row[1])
        nombre_provincia = self._to_text(row[2])
        circunscripcion = Circunscripcion(
            nombre=nombre_provincia,
            codigo=codigo,
            comunidad_nombre=nombre_comunidad,
            poblacion=self._to_int(row[3]),
            numero_mesas=self._to_int(row[4]),
            censo_sin_cera=self._to_int(row[5]),
            censo_cera=self._to_int(row[6]),
            censo_total=self._to_int(row[7]),
            votantes_cer=self._to_int(row[8]),
            votantes_cera=self._to_int(row[9]),
            votantes_total=self._to_int(row[10]),
            votos_validos_oficiales=self._to_int(row[11]),
            votos_candidaturas_oficiales=self._to_int(row[12]),
            blancos=self._to_int(row[13]),
            nulos=self._to_int(row[14]),
        )

        column_index = GENERAL_COLUMNS
        partido_index = 0
        codigos = list(partidos.keys())
        while column_index < len(row) and partido_index < len(codigos):
            partido_codigo = codigos[partido_index]
            votos = self._to_int(row[column_index])
            diputados = self._to_int(row[column_index + 1])
            if votos > 0:
                circunscripcion.agregar_resultado(
                    ResultadoPartido(
                        partido=partidos[partido_codigo],
                        votos=votos,
                        diputados=diputados,
                    )
                )
            column_index += PARTY_PAIR_SIZE
            partido_index += 1
        circunscripcion.escanos = circunscripcion.total_diputados()
        return circunscripcion

    def _to_int(self, value: object) -> int:
        """Ejecuta to int dentro de Factoria."""
        if value is None:
            return 0
        if isinstance(value, bool):
            return int(value)
        return int(value)

    def _to_text(self, value: object) -> str:
        """Ejecuta to text dentro de Factoria."""
        if value is None:
            return ""
        return str(value).strip()

    def _slugify(self, text: str) -> str:
        """Ejecuta slugify dentro de Factoria."""
        output = []
        for char in text.lower():
            if char.isalnum():
                output.append(char)
            else:
                output.append("_")
        return "".join(output).strip("_")
