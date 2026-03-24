"""Componentes reutilizables de la interfaz: mapas, gráficos, listas y widgets auxiliares."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
import math
import re
import xml.etree.ElementTree as ET

import customtkinter as ctk
from matplotlib import font_manager
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from PIL import Image, ImageColor, ImageDraw, ImageFont
from tkinter import Canvas, StringVar


PALETA = {
    "app_bg": "#EEF2F5",
    "fondo": "#FFFFFF",
    "superficie": "#F7F9FC",
    "superficie_2": "#EFF3F7",
    "pizarra": "#5B7294",
    "petroleo": "#2199BF",
    "primario": "#1698C4",
    "primario_suave": "#DDEFF5",
    "amarillo": "#F5BE00",
    "arena": "#D4C39C",
    "marfil": "#E9DFC4",
    "rojo": "#B2151B",
    "verde": "#32A06A",
    "naranja": "#F39D23",
    "rosa": "#8E678E",
    "texto": "#23384D",
    "subtexto": "#6A7B91",
    "borde": "#D7DFEA",
    "linea": "#E9EEF5",
    "gris": "#93A3B7",
    "gris_claro": "#EFF3F7",
    "chip": "#DCE2EC",
}

SECTION_COLORS = [
    PALETA["petroleo"],
    PALETA["primario"],
    PALETA["pizarra"],
    PALETA["amarillo"],
    PALETA["arena"],
    PALETA["rojo"],
]

ASSET_ROOT = Path(__file__).resolve().parent.parent / "assets"
LOGO_ROOT = ASSET_ROOT / "logos"
MAP_ROOT = ASSET_ROOT / "maps"
FONT_PATH = font_manager.findfont("DejaVu Sans")
SVG_MAP_PATH = MAP_ROOT / "spain_map.svg"
SVG_VIEWBOX = (133.965, 0.0, 443.965, 374.0)

_PROVINCE_LAYOUT = {
    "A Coruña": (1, 1), "Lugo": (2, 1), "Asturias": (3, 1), "Cantabria": (4, 1),
    "Bizkaia": (5, 1), "Gipuzkoa": (6, 1), "Navarra": (7, 1), "Girona": (10, 1),
    "Pontevedra": (1, 2), "Ourense": (2, 2), "León": (3, 2), "Palencia": (4, 2),
    "Burgos": (5, 2), "La Rioja": (6, 2), "Huesca": (8, 2), "Barcelona": (10, 2),
    "Zamora": (2, 3), "Valladolid": (3, 3), "Soria": (5, 3), "Zaragoza": (7, 3),
    "Lleida": (9, 3), "Tarragona": (10, 3), "Salamanca": (2, 4), "Ávila": (3, 4),
    "Segovia": (4, 4), "Guadalajara": (5, 4), "Teruel": (7, 4), "Castelló/Castellón": (9, 4),
    "Madrid": (4, 5), "Toledo": (4, 6), "Cuenca": (6, 5), "València/Valencia": (9, 5),
    "Cáceres": (2, 5), "Badajoz": (2, 6), "Ciudad Real": (5, 6), "Albacete": (6, 6),
    "Alacant/Alicante": (9, 6), "Murcia": (8, 7), "Jaén": (5, 7), "Córdoba": (4, 7),
    "Sevilla": (3, 8), "Huelva": (2, 8), "Cádiz": (2, 9), "Málaga": (4, 9),
    "Granada": (5, 8), "Almería": (6, 8), "Illes Balears": (11, 5), "Las Palmas": (1, 10),
    "Santa Cruz de Tenerife": (2, 10), "Ceuta": (7, 10), "Melilla": (8, 10),
}

_SVG_ID_TO_PROVINCE = {
    "pr_la_corunya": "A Coruña",
    "pr_lugo": "Lugo",
    "pr_ourense": "Ourense",
    "pr_pontevedra": "Pontevedra",
    "pr_asturias": "Asturias",
    "pr_cantabria": "Cantabria",
    "pr_vizcaya": "Bizkaia",
    "pr_guipuzcoa": "Gipuzkoa",
    "pr_alava": "Araba/Álava",
    "pr_navarra": "Navarra",
    "pr_la_rioja": "La Rioja",
    "pr_leon": "León",
    "pr_palencia": "Palencia",
    "pr_burgos": "Burgos",
    "pr_valladolid": "Valladolid",
    "pr_zamora": "Zamora",
    "pr_soria": "Soria",
    "pr_segovia": "Segovia",
    "pr_salamanca": "Salamanca",
    "pr_avila": "Ávila",
    "pr_huesca": "Huesca",
    "pr_zaragoza": "Zaragoza",
    "pr_teruel": "Teruel",
    "pr_lleida": "Lleida",
    "pr_barcelona": "Barcelona",
    "pr_tarragona": "Tarragona",
    "pr_girona": "Girona",
    "pr_castellon": "Castelló/Castellón",
    "pr_valencia": "València/Valencia",
    "pr_alicante": "Alacant/Alicante",
    "pr_murcia": "Murcia",
    "pr_madrid": "Madrid",
    "pr_guadalajara": "Guadalajara",
    "pr_cuenca": "Cuenca",
    "pr_toledo": "Toledo",
    "pr_ciudad_real": "Ciudad Real",
    "pr_albacete": "Albacete",
    "pr_caceres": "Cáceres",
    "pr_badajoz": "Badajoz",
    "pr_cordoba": "Córdoba",
    "pr_jaen": "Jaén",
    "pr_huelva": "Huelva",
    "pr_sevilla": "Sevilla",
    "pr_granada": "Granada",
    "pr_almeria": "Almería",
    "pr_malaga": "Málaga",
    "pr_cadiz": "Cádiz",
    "pr_ceuta": "Ceuta",
    "pr_melilla": "Melilla",
    "is_menorca": "Illes Balears",
    "is_mallorca": "Illes Balears",
    "is_ibiza": "Illes Balears",
    "is_formentera": "Illes Balears",
    "is_cabrera": "Illes Balears",
    "is_alegranza": "Las Palmas",
    "is_graciosa": "Las Palmas",
    "is_lanzarote": "Las Palmas",
    "is_fuerteventura": "Las Palmas",
    "is_grancanaria": "Las Palmas",
    "is_la_palma": "Santa Cruz de Tenerife",
    "is_tenerife": "Santa Cruz de Tenerife",
    "is_gomera": "Santa Cruz de Tenerife",
    "is_hierro": "Santa Cruz de Tenerife",
}

_PROVINCE_TO_COMMUNITY = {
    "A Coruña": "Galicia",
    "Lugo": "Galicia",
    "Ourense": "Galicia",
    "Pontevedra": "Galicia",
    "Asturias": "Principado de Asturias",
    "Cantabria": "Cantabria",
    "Bizkaia": "País Vasco",
    "Gipuzkoa": "País Vasco",
    "Araba/Álava": "País Vasco",
    "Navarra": "Comunidad Foral de Navarra",
    "La Rioja": "La Rioja",
    "León": "Castilla y León",
    "Palencia": "Castilla y León",
    "Burgos": "Castilla y León",
    "Valladolid": "Castilla y León",
    "Zamora": "Castilla y León",
    "Soria": "Castilla y León",
    "Segovia": "Castilla y León",
    "Salamanca": "Castilla y León",
    "Ávila": "Castilla y León",
    "Huesca": "Aragón",
    "Zaragoza": "Aragón",
    "Teruel": "Aragón",
    "Lleida": "Cataluña",
    "Barcelona": "Cataluña",
    "Tarragona": "Cataluña",
    "Girona": "Cataluña",
    "Castelló/Castellón": "Comunitat Valenciana",
    "València/Valencia": "Comunitat Valenciana",
    "Alacant/Alicante": "Comunitat Valenciana",
    "Murcia": "Región de Murcia",
    "Madrid": "Comunidad de Madrid",
    "Guadalajara": "Castilla - La Mancha",
    "Cuenca": "Castilla - La Mancha",
    "Toledo": "Castilla - La Mancha",
    "Ciudad Real": "Castilla - La Mancha",
    "Albacete": "Castilla - La Mancha",
    "Cáceres": "Extremadura",
    "Badajoz": "Extremadura",
    "Córdoba": "Andalucía",
    "Jaén": "Andalucía",
    "Huelva": "Andalucía",
    "Sevilla": "Andalucía",
    "Granada": "Andalucía",
    "Almería": "Andalucía",
    "Málaga": "Andalucía",
    "Cádiz": "Andalucía",
    "Illes Balears": "Illes Balears",
    "Las Palmas": "Canarias",
    "Santa Cruz de Tenerife": "Canarias",
    "Ceuta": "Ciudad de Ceuta",
    "Melilla": "Ciudad de Melilla",
}

_COMMUNITY_LABELS = {
    "Andalucía": "Andalucía",
    "Aragón": "Aragón",
    "Principado de Asturias": "Principado\nde Asturias",
    "Illes Balears": "Illes\nBalears",
    "Canarias": "Canarias",
    "Cantabria": "Cantabria",
    "Castilla - La Mancha": "Castilla-La\nMancha",
    "Castilla y León": "Castilla y\nLeón",
    "Cataluña": "Cataluña",
    "Extremadura": "Extremadura",
    "Galicia": "Galicia",
    "Comunidad de Madrid": "Comunidad\nde Madrid",
    "Comunidad Foral de Navarra": "Navarra",
    "País Vasco": "País Vasco",
    "Región de Murcia": "Región de\nMurcia",
    "La Rioja": "La Rioja",
    "Comunitat Valenciana": "Comunitat\nValenciana",
    "Ciudad de Ceuta": "Ceuta",
    "Ciudad de Melilla": "Melilla",
}

_SPECIAL_CIRCLE_REGIONS = {
    "Ceuta": (0.80, 0.86),
    "Melilla": (0.86, 0.88),
    "Ciudad de Ceuta": (0.80, 0.86),
    "Ciudad de Melilla": (0.86, 0.88),
}

@dataclass
class MapRegion:
    """Representa MapRegion dentro del analizador electoral."""
    name: str
    x: int
    y: int
    width: int = 1
    height: int = 1


@dataclass
class MapShape:
    """Representa MapShape dentro del analizador electoral."""
    shape_id: str
    province: str
    points: list[tuple[float, float]]


def _parse_svg_numeric_points(points_text: str) -> list[tuple[float, float]]:
    """Ejecuta parse svg numeric points como parte del flujo principal del módulo."""
    cleaned = points_text.replace("\n", " ").replace("\t", " ")
    values = [float(token) for token in re.findall(r"-?\d+(?:\.\d+)?", cleaned)]
    return [(values[index], values[index + 1]) for index in range(0, len(values) - 1, 2)]


def _parse_svg_path_points(path_data: str) -> list[tuple[float, float]]:
    """Ejecuta parse svg path points como parte del flujo principal del módulo."""
    tokens = re.findall(r"[MmLlHhVvZz]|-?\d+(?:\.\d+)?", path_data)
    points: list[tuple[float, float]] = []
    cursor = (0.0, 0.0)
    start = (0.0, 0.0)
    command = None
    index = 0
    while index < len(tokens):
        token = tokens[index]
        if re.fullmatch(r"[MmLlHhVvZz]", token):
            command = token
            index += 1
            if command in {"Z", "z"}:
                if points and points[-1] != start:
                    points.append(start)
                cursor = start
            continue
        if command is None:
            index += 1
            continue
        if command in {"M", "m"}:
            x = float(tokens[index])
            y = float(tokens[index + 1])
            index += 2
            cursor = (x, y) if command == "M" else (cursor[0] + x, cursor[1] + y)
            start = cursor
            points.append(cursor)
            command = "L" if command == "M" else "l"
            continue
        if command in {"L", "l"}:
            x = float(tokens[index])
            y = float(tokens[index + 1])
            index += 2
            cursor = (x, y) if command == "L" else (cursor[0] + x, cursor[1] + y)
            points.append(cursor)
            continue
        if command in {"H", "h"}:
            x = float(tokens[index])
            index += 1
            cursor = (x, cursor[1]) if command == "H" else (cursor[0] + x, cursor[1])
            points.append(cursor)
            continue
        if command in {"V", "v"}:
            y = float(tokens[index])
            index += 1
            cursor = (cursor[0], y) if command == "V" else (cursor[0], cursor[1] + y)
            points.append(cursor)
            continue
        index += 1
    if len(points) > 1 and points[0] == points[-1]:
        points.pop()
    return points


@lru_cache(maxsize=2)
def load_spain_map_shapes(svg_path: str) -> tuple[MapShape, ...]:
    """Ejecuta load spain map shapes como parte del flujo principal del módulo."""
    path = Path(svg_path)
    if not path.exists():
        return tuple()
    root = ET.parse(path).getroot()
    shapes: list[MapShape] = []
    for element in root.iter():
        element_id = element.attrib.get("id")
        if not element_id:
            continue
        province = _SVG_ID_TO_PROVINCE.get(element_id)
        if province is None:
            continue
        tag = element.tag.split("}")[-1]
        if tag in {"polygon", "polyline"}:
            points = _parse_svg_numeric_points(element.attrib.get("points", ""))
        elif tag == "path":
            points = _parse_svg_path_points(element.attrib.get("d", ""))
        else:
            points = []
        if len(points) >= 3:
            shapes.append(MapShape(shape_id=element_id, province=province, points=points))
    return tuple(shapes)


class Tooltip:
    """Representa Tooltip dentro del analizador electoral."""
    def __init__(self, widget):
        """Ejecuta init dentro de Tooltip."""
        self.widget = widget
        self.label: ctk.CTkLabel | None = None

    def show(self, x: int, y: int, text: str):
        """Ejecuta show dentro de Tooltip."""
        if not text:
            self.hide()
            return
        if self.label is None:
            self.label = ctk.CTkLabel(
                self.widget,
                text=text,
                fg_color=PALETA["texto"],
                text_color=PALETA["fondo"],
                corner_radius=10,
                padx=10,
                pady=6,
                justify="left",
            )
        self.label.configure(text=text)
        max_x = max(12, self.widget.winfo_width() - 220)
        max_y = max(12, self.widget.winfo_height() - 90)
        place_x = min(max(12, x + 14), max_x)
        place_y = min(max(12, y + 14), max_y)
        self.label.place(x=place_x, y=place_y)
        self.label.lift()

    def hide(self):
        """Ejecuta hide dentro de Tooltip."""
        if self.label is not None:
            self.label.place_forget()


class AssetManager:
    """Representa AssetManager dentro del analizador electoral."""
    _image_cache: dict[tuple[str, str, int], ctk.CTkImage] = {}

    @classmethod
    def logo_image(cls, code: str, color: str, size: int = 26, path: str | None = None) -> ctk.CTkImage:
        """Ejecuta logo image dentro de AssetManager."""
        cache_key = (code, color, size)
        image = cls._image_cache.get(cache_key)
        if image is not None:
            return image
        pil_image = None
        if path:
            file_path = Path(path)
            if file_path.exists():
                pil_image = Image.open(file_path).convert("RGBA")
        if pil_image is None:
            pil_image = cls._fallback_logo(code, color, size)
        else:
            pil_image = pil_image.resize((size, size))
        image = ctk.CTkImage(light_image=pil_image, dark_image=pil_image, size=(size, size))
        cls._image_cache[cache_key] = image
        return image

    @classmethod
    def file_image(cls, key: str, file_path: str, size: tuple[int, int]) -> ctk.CTkImage:
        """Ejecuta file image dentro de AssetManager."""
        cache_key = (f"file:{key}:{file_path}", "#000000", size[0] * 1000 + size[1])
        image = cls._image_cache.get(cache_key)
        if image is not None:
            return image
        pil_image = Image.open(file_path).convert("RGBA")
        pil_image.thumbnail(size)
        canvas = Image.new("RGBA", size, (255, 255, 255, 0))
        x = (size[0] - pil_image.width) // 2
        y = (size[1] - pil_image.height) // 2
        canvas.paste(pil_image, (x, y), pil_image)
        image = ctk.CTkImage(light_image=canvas, dark_image=canvas, size=size)
        cls._image_cache[cache_key] = image
        return image

    @classmethod
    def icon_image(cls, name: str, size: int = 22) -> ctk.CTkImage:
        """Ejecuta icon image dentro de AssetManager."""
        cache_key = (f"icon:{name}", "#000000", size)
        image = cls._image_cache.get(cache_key)
        if image is not None:
            return image
        if name == "reset":
            pil_image = cls._draw_reset_icon(size)
        else:
            pil_image = cls._fallback_logo(name[:2].upper(), PALETA["pizarra"], size)
        image = ctk.CTkImage(light_image=pil_image, dark_image=pil_image, size=(size, size))
        cls._image_cache[cache_key] = image
        return image

    @classmethod
    def _fallback_logo(cls, code: str, color: str, size: int) -> Image.Image:
        """Ejecuta fallback logo dentro de AssetManager."""
        image = Image.new("RGBA", (size, size), (255, 255, 255, 0))
        draw = ImageDraw.Draw(image)
        draw.rounded_rectangle((0, 0, size - 1, size - 1), radius=max(6, size // 4), fill=color)
        font = ImageFont.truetype(FONT_PATH, max(10, size // 3))
        text = (code[:4] if code else "?").upper()
        bbox = draw.textbbox((0, 0), text, font=font)
        width = bbox[2] - bbox[0]
        height = bbox[3] - bbox[1]
        draw.text(((size - width) / 2, (size - height) / 2 - 1), text, fill="white", font=font)
        return image

    @classmethod
    def _draw_reset_icon(cls, size: int) -> Image.Image:
        """Ejecuta draw reset icon dentro de AssetManager."""
        image = Image.new("RGBA", (size, size), (255, 255, 255, 0))
        draw = ImageDraw.Draw(image)
        draw.ellipse((1, 1, size - 2, size - 2), fill=PALETA["pizarra"])
        inset = max(4, size // 4)
        draw.arc((inset, inset, size - inset, size - inset), start=35, end=300, fill="white", width=max(2, size // 10))
        arrow = [
            (size * 0.68, size * 0.18),
            (size * 0.86, size * 0.26),
            (size * 0.72, size * 0.38),
        ]
        draw.polygon(arrow, fill="white")
        return image


class DashboardCard(ctk.CTkFrame):
    """Representa DashboardCard dentro del analizador electoral."""
    def __init__(self, master, title: str, subtitle: str | None = None):
        """Ejecuta init dentro de DashboardCard."""
        super().__init__(
            master,
            fg_color=PALETA["fondo"],
            corner_radius=22,
            border_width=1,
            border_color=PALETA["borde"],
        )
        self.header = ctk.CTkFrame(self, fg_color="transparent")
        self.header.pack(fill="x", padx=20, pady=(16, 8))
        ctk.CTkLabel(
            self.header,
            text=title,
            font=("Segoe UI", 15, "bold"),
            text_color=PALETA["texto"],
        ).pack(anchor="w")
        if subtitle:
            ctk.CTkLabel(
                self.header,
                text=subtitle,
                font=("Segoe UI", 11),
                text_color=PALETA["subtexto"],
                justify="left",
                wraplength=520,
            ).pack(anchor="w", pady=(4, 0))
        self.body = ctk.CTkFrame(self, fg_color="transparent")
        self.body.pack(fill="both", expand=True, padx=20, pady=(0, 18))


class PartyBadge(ctk.CTkFrame):
    """Representa PartyBadge dentro del analizador electoral."""
    def __init__(
        self,
        master,
        code: str,
        name: str,
        color: str,
        logo_path: str | None = None,
        detail: str = "",
        compact: bool = False,
        selected: bool = False,
        command=None,
        solid: bool = False,
    ):
        """Ejecuta init dentro de PartyBadge."""
        background = color if solid else (PALETA["superficie_2"] if selected else PALETA["superficie"])
        text_color = contrast_text_color(color) if solid else PALETA["texto"]
        secondary_text = text_color if solid else PALETA["subtexto"]
        detail_text = text_color if solid else color
        super().__init__(
            master,
            fg_color=background,
            corner_radius=16,
            border_width=3 if selected else 1,
            border_color="#111111" if solid and selected else (color if selected else PALETA["borde"]),
            cursor="hand2" if command else "arrow",
        )
        icon_size = 22 if compact else 26
        icon = AssetManager.logo_image(code, color, icon_size, logo_path)
        ctk.CTkLabel(self, image=icon, text="").pack(side="left", padx=(10, 8), pady=10)
        self._icon_ref = icon
        text_frame = ctk.CTkFrame(self, fg_color="transparent")
        text_frame.pack(side="left", fill="both", expand=True, padx=(0, 10), pady=8)
        ctk.CTkLabel(text_frame, text=code, font=("Segoe UI", 11 if compact else 12, "bold"), text_color=text_color).pack(anchor="w")
        ctk.CTkLabel(
            text_frame,
            text=name,
            font=("Segoe UI", 9 if compact else 10),
            text_color=secondary_text,
            wraplength=120 if compact else 190,
            justify="left",
        ).pack(anchor="w")
        if detail:
            ctk.CTkLabel(
                text_frame,
                text=detail,
                font=("Segoe UI", 9 if compact else 10),
                text_color=detail_text,
                wraplength=130 if compact else 190,
                justify="left",
            ).pack(anchor="w", pady=(3, 0))
        if command is not None:
            self._bind_recursive_click(command)

    def _bind_recursive_click(self, command):
        """Ejecuta bind recursive click dentro de PartyBadge."""
        def _callback(_event=None):
            command()
        widgets = [self, *self.winfo_children()]
        for widget in list(widgets):
            widgets.extend(widget.winfo_children())
        for widget in widgets:
            widget.bind("<Button-1>", _callback)


class ReliefTab(ctk.CTkButton):
    """Representa ReliefTab dentro del analizador electoral."""
    def __init__(self, master, text: str, command, accent_color: str, style: str = "outline"):
        """Ejecuta init dentro de ReliefTab."""
        super().__init__(
            master,
            text=text,
            command=command,
            height=44,
            corner_radius=18,
            fg_color=PALETA["chip"],
            hover_color=PALETA["superficie_2"],
            text_color=PALETA["pizarra"],
            border_width=1,
            border_color="#C7D3E2",
            font=("Segoe UI", 12, "bold"),
        )
        self.accent_color = accent_color
        self.style = style

    def set_active(self, active: bool) -> None:
        """Ejecuta set active dentro de ReliefTab."""
        if self.style == "fill":
            if active:
                self.configure(
                    fg_color=self.accent_color,
                    hover_color=self.accent_color,
                    text_color=PALETA["texto"] if self.accent_color in {PALETA['amarillo'], PALETA['arena'], PALETA['marfil']} else PALETA["fondo"],
                    border_color=self.accent_color,
                )
            else:
                self.configure(
                    fg_color=PALETA["chip"],
                    hover_color=PALETA["superficie_2"],
                    text_color=PALETA["pizarra"],
                    border_color="#C7D3E2",
                )
            return
        if active:
            self.configure(
                fg_color=PALETA["fondo"],
                hover_color=PALETA["fondo"],
                text_color=self.accent_color,
                border_color=self.accent_color,
                border_width=1,
            )
        else:
            self.configure(
                fg_color=PALETA["chip"],
                hover_color=PALETA["superficie_2"],
                text_color=PALETA["pizarra"],
                border_color="#C7D3E2",
                border_width=1,
            )


class TopTabNav(ctk.CTkFrame):
    """Representa TopTabNav dentro del analizador electoral."""
    def __init__(self, master, labels: list[str], callback, style: str = "outline"):
        """Ejecuta init dentro de TopTabNav."""
        super().__init__(master, fg_color="transparent")
        self.callback = callback
        self.buttons: list[ReliefTab] = []
        self.style = style
        for index, label in enumerate(labels):
            color = SECTION_COLORS[index % len(SECTION_COLORS)]
            button = ReliefTab(self, label, lambda idx=index: self._on_click(idx), color, style=style)
            button.pack(side="left", padx=(0, 10), pady=2)
            self.buttons.append(button)
        self.set_active(0)

    def _on_click(self, index: int) -> None:
        """Ejecuta on click dentro de TopTabNav."""
        self.set_active(index)
        self.callback(index)

    def set_active(self, index: int) -> None:
        """Ejecuta set active dentro de TopTabNav."""
        for button_index, button in enumerate(self.buttons):
            button.set_active(button_index == index)


class SubTabSwitch(TopTabNav):
    """Representa SubTabSwitch dentro del analizador electoral."""
    def __init__(self, master, labels: list[str], callback, accent_colors: list[str] | None = None):
        """Ejecuta init dentro de SubTabSwitch."""
        super().__init__(master, [], callback, style="fill")
        for child in self.winfo_children():
            child.destroy()
        self.buttons = []
        accent_colors = accent_colors or [PALETA["amarillo"], PALETA["arena"], PALETA["primario_suave"]]
        for index, label in enumerate(labels):
            color = accent_colors[index % len(accent_colors)]
            button = ReliefTab(self, label, lambda idx=index: self._on_click(idx), color, style="fill")
            button.pack(side="left", padx=(0, 10), pady=2)
            self.buttons.append(button)
        self.set_active(0)


class DropdownFilter(ctk.CTkOptionMenu):
    """Representa DropdownFilter dentro del analizador electoral."""
    def __init__(self, master, values: list[str], variable: StringVar, command):
        """Ejecuta init dentro de DropdownFilter."""
        super().__init__(
            master,
            values=values,
            variable=variable,
            command=command,
            fg_color=PALETA["fondo"],
            button_color=PALETA["fondo"],
            button_hover_color=PALETA["superficie_2"],
            text_color=PALETA["texto"],
            dropdown_fg_color=PALETA["fondo"],
            dropdown_text_color=PALETA["texto"],
            dropdown_hover_color=PALETA["gris_claro"],
            width=190,
            corner_radius=16,
            font=("Segoe UI", 11, "bold"),
            anchor="w",
        )


class ChartPanel(DashboardCard):
    """Representa ChartPanel dentro del analizador electoral."""
    def __init__(self, master, title: str, subtitle: str | None = None, legend_width: int = 200):
        """Ejecuta init dentro de ChartPanel."""
        super().__init__(master, title, subtitle)
        self.chart_frame = ctk.CTkFrame(self.body, fg_color="transparent")
        self.chart_frame.pack(fill="both", expand=True)
        self.figure = Figure(figsize=(5.2, 3.4), dpi=100)
        self.axis = self.figure.add_subplot(111)
        self.axis.set_facecolor(PALETA["fondo"])
        self.figure.patch.set_facecolor(PALETA["fondo"])
        self.canvas = FigureCanvasTkAgg(self.figure, master=self.chart_frame)
        self.canvas.get_tk_widget().pack(side="left", fill="both", expand=True)
        self.legend_frame = ctk.CTkScrollableFrame(self.chart_frame, width=legend_width, fg_color="transparent")
        self.status_label = ctk.CTkLabel(self.body, text="", text_color=PALETA["subtexto"], justify="left", font=("Segoe UI", 10))
        self._pie_entries: list[dict[str, object]] = []
        self._wedges = []
        self._current_hover = None
        self.figure.canvas.mpl_connect("motion_notify_event", self._on_hover)

    def enable_legend(self, enabled: bool) -> None:
        """Ejecuta enable legend dentro de ChartPanel."""
        if enabled and not self.legend_frame.winfo_manager():
            self.legend_frame.pack(side="right", fill="y", padx=(12, 0))
        elif not enabled and self.legend_frame.winfo_manager():
            self.legend_frame.pack_forget()

    def _show_status(self, text: str = "") -> None:
        """Ejecuta show status dentro de ChartPanel."""
        if text and not self.status_label.winfo_manager():
            self.status_label.pack(anchor="w", pady=(8, 0))
        elif not text and self.status_label.winfo_manager():
            self.status_label.pack_forget()
        self.status_label.configure(text=text)

    def draw_donut(self, entries: list[dict[str, object]], value_label: str, total_value: float | int | None = None):
        """Ejecuta draw donut dentro de ChartPanel."""
        self.enable_legend(True)
        self.axis.clear()
        self._pie_entries = entries
        self._wedges = []
        values = [entry["valor"] for entry in entries]
        colors = [entry["color"] for entry in entries]
        if values:
            wedges, _ = self.axis.pie(
                values,
                labels=None,
                colors=colors,
                startangle=90,
                wedgeprops={"width": 0.25, "edgecolor": PALETA["fondo"], "linewidth": 4},
            )
            self._wedges = list(wedges)
            total = total_value if total_value is not None else sum(values)
            center_text = f"{int(round(total)):,}".replace(",", ".")
            center_font = 17 if len(center_text) > 8 else 22
            self.axis.text(
                0,
                0.08,
                center_text,
                ha="center",
                va="center",
                fontsize=center_font,
                fontweight="bold",
                color=PALETA["texto"],
            )
            self.axis.text(
                0,
                -0.12,
                f"Total {value_label.lower()}",
                ha="center",
                va="center",
                fontsize=11,
                color=PALETA["subtexto"],
            )
        self.axis.set_aspect("equal")
        self.axis.axis("off")
        self.canvas.draw_idle()
        self._render_legend(entries)
        self._show_status("Pasa el ratón sobre el donut para ver detalle por candidatura.")

    def draw_bar(
        self,
        labels: list[str],
        values: list[float],
        color: str | list[str],
        x_label: str = "%",
        orientation: str = "vertical",
        annotate: bool = True,
    ):
        """Ejecuta draw bar dentro de ChartPanel."""
        self.enable_legend(False)
        self.axis.clear()
        colors = color if isinstance(color, list) else [color] * len(values)
        if orientation == "horizontal":
            bars = self.axis.barh(labels, values, color=colors)
            self.axis.invert_yaxis()
            self.axis.grid(axis="x", color=PALETA["linea"])
            self.axis.set_xlabel(x_label, color=PALETA["subtexto"])
            self.axis.tick_params(axis="y", labelsize=9, colors=PALETA["texto"])
            if values:
                self.axis.set_xlim(0, max(values) * (1.18 if annotate else 1.05))
            if annotate:
                for bar, value in zip(bars, values):
                    self.axis.text(
                        bar.get_width() + max(values or [0]) * 0.02,
                        bar.get_y() + bar.get_height() / 2,
                        f"{value:.1f}{x_label}",
                        va="center",
                        ha="left",
                        fontsize=9,
                        color=PALETA["texto"],
                    )
        else:
            bars = self.axis.bar(labels, values, color=colors, edgecolor=colors, linewidth=0)
            self.axis.grid(axis="y", color=PALETA["linea"])
            self.axis.set_axisbelow(True)
            self.axis.tick_params(axis="x", labelsize=9, colors=PALETA["subtexto"], rotation=0)
            if values:
                self.axis.set_ylim(0, max(values) * (1.18 if annotate else 1.05))
            if annotate:
                y_offset = max(values or [0]) * 0.03 if values else 0
                for bar, value in zip(bars, values):
                    self.axis.text(
                        bar.get_x() + bar.get_width() / 2,
                        bar.get_height() + y_offset,
                        f"{value:.1f}{x_label}",
                        ha="center",
                        va="bottom",
                        fontsize=9,
                        color=PALETA["texto"],
                    )
        self.axis.tick_params(axis="y", labelsize=9, colors=PALETA["subtexto"])
        self.axis.spines["top"].set_visible(False)
        self.axis.spines["right"].set_visible(False)
        self.axis.spines["left"].set_color(PALETA["linea"])
        self.axis.spines["bottom"].set_color(PALETA["linea"])
        self.axis.set_facecolor(PALETA["fondo"])
        self.figure.tight_layout(pad=1.4)
        self.canvas.draw_idle()
        self._show_status("")

    def _render_legend(self, entries: list[dict[str, object]]) -> None:
        """Ejecuta render legend dentro de ChartPanel."""
        for widget in self.legend_frame.winfo_children():
            widget.destroy()
        for entry in entries[:6]:
            row = ctk.CTkFrame(self.legend_frame, fg_color="transparent")
            row.pack(fill="x", pady=6)
            bullet = ctk.CTkFrame(row, width=16, height=16, fg_color=entry["color"], corner_radius=10)
            bullet.pack(side="left", padx=(0, 10))
            bullet.pack_propagate(False)
            ctk.CTkLabel(row, text=f"{entry['codigo']}  {entry['porcentaje']:.0f}%", text_color=PALETA["texto"], font=("Segoe UI", 11, "bold")).pack(side="left")

    def _on_hover(self, event):
        """Ejecuta on hover dentro de ChartPanel."""
        if not self._wedges:
            return
        active_index = None
        for index, wedge in enumerate(self._wedges):
            contains, _ = wedge.contains(event)
            if contains:
                active_index = index
                break
        if active_index == self._current_hover:
            return
        self._current_hover = active_index
        for wedge in self._wedges:
            wedge.set_linewidth(4)
            wedge.set_edgecolor(PALETA["fondo"])
        if active_index is None:
            self._show_status("Pasa el ratón sobre el donut para ver detalle por candidatura.")
            self.canvas.draw_idle()
            return
        wedge = self._wedges[active_index]
        wedge.set_linewidth(5)
        wedge.set_edgecolor(PALETA["texto"])
        entry = self._pie_entries[active_index]
        status = (
            f"{entry['nombre']} ({entry['codigo']}) · {entry['votos']:,} votos · "
            f"{entry['porcentaje']:.2f}% · {entry['escanos']} escaños"
        ).replace(",", ".")
        self._show_status(status)
        self.canvas.draw_idle()


def contrast_text_color(color: str) -> str:
    """Ejecuta contrast text color como parte del flujo principal del módulo."""
    try:
        r, g, b = ImageColor.getrgb(color)
    except Exception:
        return PALETA["fondo"]
    luminance = (0.299 * r + 0.587 * g + 0.114 * b) / 255
    return PALETA["texto"] if luminance >= 0.62 else PALETA["fondo"]


class RankingList(DashboardCard):
    """Representa RankingList dentro del analizador electoral."""
    def __init__(self, master, title: str, subtitle: str | None = None):
        """Ejecuta init dentro de RankingList."""
        super().__init__(master, title, subtitle)
        self.list_frame = ctk.CTkScrollableFrame(self.body, fg_color="transparent")
        self.list_frame.pack(fill="both", expand=True)

    def set_rows(self, rows: list[dict[str, object]]):
        """Ejecuta set rows dentro de RankingList."""
        for widget in self.list_frame.winfo_children():
            widget.destroy()
        if not rows:
            ctk.CTkLabel(self.list_frame, text="Sin datos disponibles.", text_color=PALETA["subtexto"]).pack(anchor="w", pady=12)
            return
        for index, row in enumerate(rows, start=1):
            color = str(row.get("accent", PALETA["pizarra"]))
            container = ctk.CTkFrame(self.list_frame, fg_color=PALETA["superficie"], corner_radius=16, border_width=1, border_color=PALETA["borde"])
            container.pack(fill="x", pady=5)
            left = ctk.CTkFrame(container, fg_color="transparent")
            left.pack(side="left", fill="both", expand=True, padx=12, pady=10)
            ctk.CTkLabel(left, text=f"{index}", width=24, text_color=color, font=("Segoe UI", 12, "bold")).pack(side="left")
            text_frame = ctk.CTkFrame(left, fg_color="transparent")
            text_frame.pack(side="left", fill="both", expand=True)
            ctk.CTkLabel(text_frame, text=str(row.get("label", "")), anchor="w", text_color=PALETA["texto"], font=("Segoe UI", 11, "bold"), wraplength=250, justify="left").pack(anchor="w")
            if row.get("subtext"):
                ctk.CTkLabel(text_frame, text=str(row["subtext"]), anchor="w", text_color=PALETA["subtexto"], font=("Segoe UI", 10), wraplength=260, justify="left").pack(anchor="w", pady=(2, 0))
            badge = ctk.CTkLabel(
                container,
                text=str(row.get("value", "")),
                text_color=contrast_text_color(color),
                fg_color=color,
                corner_radius=12,
                font=("Segoe UI", 11, "bold"),
                padx=12,
                pady=6,
            )
            badge.pack(side="right", padx=12)


class PartyGridPanel(DashboardCard):
    """Representa PartyGridPanel dentro del analizador electoral."""
    def __init__(self, master, title: str, subtitle: str | None = None):
        """Ejecuta init dentro de PartyGridPanel."""
        super().__init__(master, title, subtitle)
        self.scroll = ctk.CTkScrollableFrame(self.body, fg_color="transparent")
        self.scroll.pack(fill="both", expand=True)

    def set_parties(
        self,
        parties: list[dict[str, object]],
        empty_message: str,
        on_select=None,
        selected_code: str | None = None,
        selected_codes: list[str] | None = None,
        columns: int = 2,
        compact: bool = False,
        solid: bool = False,
    ):
        """Ejecuta set parties dentro de PartyGridPanel."""
        for widget in self.scroll.winfo_children():
            widget.destroy()
        if not parties:
            ctk.CTkLabel(self.scroll, text=empty_message, text_color=PALETA["subtexto"]).pack(anchor="w", pady=10)
            return
        selected = set(selected_codes or [])
        if selected_code is not None:
            selected.add(selected_code)
        columns = max(1, columns)
        for column in range(columns):
            self.scroll.grid_columnconfigure(column, weight=1)
        for index, party in enumerate(parties):
            row = index // columns
            column = index % columns
            badge = PartyBadge(
                self.scroll,
                party["codigo"],
                party["nombre"],
                party["color"],
                party.get("logo_path"),
                party.get("detail", ""),
                compact=compact,
                selected=party["codigo"] in selected,
                command=(lambda code=party["codigo"]: on_select(code)) if on_select else None,
                solid=solid,
            )
            badge.grid(row=row, column=column, sticky="nsew", padx=6, pady=6)


class AuditSemaphore(ctk.CTkFrame):
    """Representa AuditSemaphore dentro del analizador electoral."""
    def __init__(self, master):
        """Ejecuta init dentro de AuditSemaphore."""
        super().__init__(master, fg_color=PALETA["fondo"], corner_radius=18, border_width=1, border_color=PALETA["borde"])
        self.indicator = Canvas(self, width=28, height=28, bg=PALETA["fondo"], highlightthickness=0)
        self.indicator.pack(side="left", padx=12, pady=12)
        self.label = ctk.CTkLabel(self, text="Pendiente", text_color=PALETA["texto"], font=("Segoe UI", 12, "bold"))
        self.label.pack(side="left", padx=(0, 12))
        self.set_state("warning", "Auditoría pendiente")

    def set_state(self, state: str, text: str):
        """Ejecuta set state dentro de AuditSemaphore."""
        if state == "ok":
            color = PALETA["verde"]
        elif state == "error":
            color = PALETA["rojo"]
        else:
            color = PALETA["amarillo"]
        self.indicator.delete("all")
        self.indicator.create_oval(4, 4, 24, 24, fill=color, outline="")
        self.label.configure(text=text)


class DhondtTable(DashboardCard):
    """Representa DhondtTable dentro del analizador electoral."""
    def __init__(self, master):
        """Ejecuta init dentro de DhondtTable."""
        super().__init__(master, "Reparto por circunscripción", "Excel frente a simulación y cocientes más relevantes")
        self.table = ctk.CTkScrollableFrame(self.body, fg_color="transparent")
        self.table.pack(fill="both", expand=True)

    def set_rows(self, rows: list[dict[str, object]]):
        """Ejecuta set rows dentro de DhondtTable."""
        for widget in self.table.winfo_children():
            widget.destroy()
        header = ctk.CTkFrame(self.table, fg_color="transparent")
        header.pack(fill="x", pady=(0, 6))
        for text, width in (("Candidatura", 110), ("Excel", 60), ("D’Hondt", 70), ("Cocientes", 1)):
            kwargs = {"text": text, "anchor": "w", "text_color": PALETA["subtexto"], "font": ("Segoe UI", 10, "bold")}
            if width != 1:
                kwargs["width"] = width
            ctk.CTkLabel(header, **kwargs).pack(side="left", padx=(0, 8), fill="x", expand=(width == 1))
        for row in rows:
            container = ctk.CTkFrame(self.table, fg_color=PALETA["superficie"], corner_radius=14, border_width=1, border_color=PALETA["borde"])
            container.pack(fill="x", pady=4)
            ctk.CTkLabel(container, text=row["codigo"], width=110, anchor="w", text_color=PALETA["texto"], font=("Segoe UI", 11, "bold")).pack(side="left", padx=(12, 8), pady=10)
            ctk.CTkLabel(container, text=str(row["oficial"]), width=60, anchor="w", text_color=PALETA["texto"], font=("Segoe UI", 11)).pack(side="left")
            ctk.CTkLabel(container, text=str(row["calculado"]), width=70, anchor="w", text_color=row["accent"], font=("Segoe UI", 11, "bold")).pack(side="left")
            ctk.CTkLabel(container, text=row["cocientes"], anchor="w", text_color=PALETA["subtexto"], font=("Segoe UI", 10), wraplength=340, justify="left").pack(side="left", fill="x", expand=True, padx=(0, 12))


class LastSeatCard(DashboardCard):
    """Representa LastSeatCard dentro del analizador electoral."""
    def __init__(self, master):
        """Ejecuta init dentro de LastSeatCard."""
        super().__init__(master, "El Último Escaño", "Resumen técnico del ganador y del partido más cercano")
        self.text = ctk.CTkTextbox(self.body, fg_color=PALETA["superficie"], text_color=PALETA["texto"], border_width=0, wrap="word")
        self.text.pack(fill="both", expand=True)
        self.text.configure(state="disabled")

    def set_content(self, text: str):
        """Ejecuta set content dentro de LastSeatCard."""
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        self.text.insert("1.0", text)
        self.text.configure(state="disabled")


class TerritorialSlider(DashboardCard):
    """Representa TerritorialSlider dentro del analizador electoral."""
    def __init__(self, master, title: str, subtitle: str, from_: int, to: int, command):
        """Ejecuta init dentro de TerritorialSlider."""
        super().__init__(master, title, subtitle)
        self.external_command = command
        self.value_label = ctk.CTkLabel(self.body, text=str(from_), text_color=PALETA["primario"], font=("Segoe UI", 18, "bold"))
        self.value_label.pack(anchor="w")
        self.slider = ctk.CTkSlider(self.body, from_=from_, to=to, number_of_steps=to - from_, command=self._on_change, progress_color=PALETA["primario"], button_color=PALETA["fondo"], button_hover_color=PALETA["superficie_2"])
        self.slider.pack(fill="x", pady=(10, 0))
        self.slider.set(from_)

    def _on_change(self, value: float):
        """Ejecuta on change dentro de TerritorialSlider."""
        integer_value = int(round(value))
        self.value_label.configure(text=str(integer_value))
        self.external_command(integer_value)


class RareStatsSlider(TerritorialSlider):
    """Representa RareStatsSlider dentro del analizador electoral."""
    pass


class PowerBar(DashboardCard):
    """Representa PowerBar dentro del analizador electoral."""
    def __init__(self, master):
        """Ejecuta init dentro de PowerBar."""
        super().__init__(master, "Barra de poder", "Objetivo móvil contra la mayoría")
        self.canvas = Canvas(self.body, height=92, bg=PALETA["fondo"], highlightthickness=0)
        self.canvas.pack(fill="x", expand=True)
        self.status = ctk.CTkLabel(self.body, text="0 escaños", text_color=PALETA["texto"], font=("Segoe UI", 12, "bold"))
        self.status.pack(anchor="w", pady=(8, 2))
        self.breakdown = ctk.CTkLabel(
            self.body,
            text="Selecciona partidos para ver su reparto dentro de la coalición.",
            text_color=PALETA["subtexto"],
            font=("Segoe UI", 10),
            justify="left",
            wraplength=420,
        )
        self.breakdown.pack(anchor="w")

    def _contrast_text(self, hex_color: str) -> str:
        """Ejecuta contrast text dentro de PowerBar."""
        try:
            r, g, b = ImageColor.getrgb(hex_color)
        except Exception:
            return PALETA["fondo"]
        luminance = (0.299 * r + 0.587 * g + 0.114 * b) / 255
        return PALETA["texto"] if luminance > 0.72 else PALETA["fondo"]

    def draw(self, total: int, mayoria: int, party_segments: list[dict[str, object]], state: str):
        """Ejecuta draw dentro de PowerBar."""
        self.canvas.delete("all")
        self.canvas.update_idletasks()
        width = max(self.canvas.winfo_width(), 320)
        x1 = 14
        x2 = width - 14
        y1 = 28
        y2 = 56
        radius = 12
        self.canvas.create_rectangle(x1, y1, x2, y2, fill=PALETA["gris_claro"], outline=PALETA["borde"], width=1)
        track = x2 - x1
        per_seat = track / 350
        current_x = x1

        visible_segments = [segment for segment in party_segments if int(segment.get("escanos", 0)) > 0]
        for segment in visible_segments:
            seats = int(segment["escanos"])
            color = str(segment["color"])
            width_segment = seats * per_seat
            next_x = min(x2, current_x + width_segment)
            self.canvas.create_rectangle(current_x, y1, next_x, y2, fill=color, outline="")

            percentage = 0.0 if total <= 0 else (seats / total) * 100
            center_x = current_x + (next_x - current_x) / 2
            if next_x - current_x >= 64:
                label = f"{segment['codigo']} {percentage:.0f}%"
                self.canvas.create_text(
                    center_x,
                    (y1 + y2) / 2,
                    text=label,
                    fill=self._contrast_text(color),
                    font=("Segoe UI", 10, "bold"),
                )
            elif next_x - current_x >= 36:
                self.canvas.create_text(
                    center_x,
                    (y1 + y2) / 2,
                    text=str(segment['codigo']),
                    fill=self._contrast_text(color),
                    font=("Segoe UI", 9, "bold"),
                )
            current_x = next_x

        goal_x = x1 + mayoria * per_seat
        goal_color = PALETA["rojo"] if total < mayoria else PALETA["verde"]
        self.canvas.create_line(goal_x, y1 - 12, goal_x, y2 + 12, fill=goal_color, width=3)
        self.canvas.create_text(goal_x, y1 - 16, text=str(mayoria), fill=goal_color, font=("Segoe UI", 10, "bold"))

        self.status.configure(text=f"{total} escaños · {state}")
        if not visible_segments:
            self.breakdown.configure(text="Selecciona partidos para ver qué porcentaje aporta cada uno a la barra.")
            return
        parts = []
        for segment in visible_segments:
            seats = int(segment["escanos"])
            percentage = 0.0 if total <= 0 else (seats / total) * 100
            parts.append(f"{segment['codigo']} {percentage:.1f}%")
        self.breakdown.configure(text=" · ".join(parts))


class CoalitionStateBadge(ctk.CTkLabel):
    """Representa CoalitionStateBadge dentro del analizador electoral."""
    def __init__(self, master, text: str = ""):
        """Ejecuta init dentro de CoalitionStateBadge."""
        super().__init__(master, text=text, fg_color=PALETA["chip"], corner_radius=14, text_color=PALETA["texto"], padx=12, pady=6, font=("Segoe UI", 11, "bold"))

    def set_state(self, text: str):
        """Ejecuta set state dentro de CoalitionStateBadge."""
        color = PALETA["gris"]
        text_color = PALETA["fondo"]
        if "sin" not in text:
            color = PALETA["verde"]
        if "muy" in text:
            color = PALETA["amarillo"]
            text_color = PALETA["texto"]
        self.configure(text=text, fg_color=color, text_color=text_color)


class CombinationList(DashboardCard):
    """Representa CombinationList dentro del analizador electoral."""
    def __init__(self, master, command):
        """Ejecuta init dentro de CombinationList."""
        super().__init__(master, "Combinaciones matemáticas", "Pulsa una combinación para trasladarla al arco")
        self.command = command
        self.list_frame = ctk.CTkScrollableFrame(self.body, fg_color="transparent")
        self.list_frame.pack(fill="both", expand=True)

    def set_rows(self, combinations):
        """Ejecuta set rows dentro de CombinationList."""
        for widget in self.list_frame.winfo_children():
            widget.destroy()
        if not combinations:
            ctk.CTkLabel(self.list_frame, text="No hay combinaciones calculadas.", text_color=PALETA["subtexto"]).pack(anchor="w", pady=10)
            return
        for combination in combinations:
            if combination.tipo == "inviable":
                accent = PALETA["gris"]
            elif combination.tipo == "mínima ganadora":
                accent = PALETA["verde"]
            elif combination.tipo == "ganadora":
                accent = PALETA["petroleo"]
            else:
                accent = PALETA["amarillo"]
            button = ctk.CTkButton(
                self.list_frame,
                text=f"{' + '.join(combination.partidos)}    {combination.escanos}    {combination.diferencia:+d}",
                fg_color=PALETA["superficie"],
                hover_color=PALETA["gris_claro"],
                text_color=PALETA["texto"],
                anchor="w",
                border_width=1,
                border_color=accent,
                corner_radius=14,
                command=lambda combo=combination: self.command(combo),
            )
            button.pack(fill="x", pady=4)


class StickyControlBar(ctk.CTkFrame):
    """Representa StickyControlBar dentro del analizador electoral."""
    def __init__(self, master):
        """Ejecuta init dentro de StickyControlBar."""
        super().__init__(master, fg_color="transparent")


class PartyLegend(DashboardCard):
    """Representa PartyLegend dentro del analizador electoral."""
    def __init__(self, master, title: str = "Partidos"):
        """Ejecuta init dentro de PartyLegend."""
        super().__init__(master, title, "Selector de candidaturas con representación")
        self.list_frame = ctk.CTkScrollableFrame(self.body, fg_color="transparent")
        self.list_frame.pack(fill="both", expand=True)
        self.checkboxes: dict[str, ctk.CTkCheckBox] = {}

    def populate(self, parties: list[dict[str, object]], command, suggested: set[str] | None = None):
        """Ejecuta populate dentro de PartyLegend."""
        suggested = suggested or set()
        selected = {codigo for codigo, checkbox in self.checkboxes.items() if checkbox.get() == 1}
        for widget in self.list_frame.winfo_children():
            widget.destroy()
        self.checkboxes.clear()
        for party in parties:
            frame = ctk.CTkFrame(self.list_frame, fg_color=PALETA["superficie"], corner_radius=16, border_width=1, border_color=PALETA["borde"])
            frame.pack(fill="x", pady=4)
            left = ctk.CTkFrame(frame, fg_color="transparent")
            left.pack(side="left", fill="x", expand=True, padx=10, pady=8)
            icon = AssetManager.logo_image(party["codigo"], party["color"], 24, party.get("logo_path"))
            ctk.CTkLabel(left, image=icon, text="").pack(side="left", padx=(0, 8))
            frame._icon_ref = icon
            text_frame = ctk.CTkFrame(left, fg_color="transparent")
            text_frame.pack(side="left", fill="x", expand=True)
            ctk.CTkLabel(text_frame, text=party["codigo"], text_color=PALETA["texto"], font=("Segoe UI", 11, "bold")).pack(anchor="w")
            badge_text = f"{party['escanos']} escaños"
            if party["codigo"] in suggested:
                badge_text += " · sugerido"
            ctk.CTkLabel(text_frame, text=badge_text, text_color=PALETA["subtexto"], font=("Segoe UI", 10)).pack(anchor="w")
            checkbox = ctk.CTkCheckBox(
                frame,
                text="",
                width=24,
                fg_color=party["color"],
                hover_color=party["color"],
                border_color=PALETA["borde"],
                command=lambda code=party["codigo"]: command(code),
            )
            checkbox.pack(side="right", padx=12)
            if party["codigo"] in selected:
                checkbox.select()
            self.checkboxes[party["codigo"]] = checkbox

    def set_selected(self, selected_codes: list[str]):
        """Ejecuta set selected dentro de PartyLegend."""
        selected = set(selected_codes)
        for codigo, checkbox in self.checkboxes.items():
            if codigo in selected:
                checkbox.select()
            else:
                checkbox.deselect()


@dataclass
class SeatUnit:
    """Representa SeatUnit dentro del analizador electoral."""
    x: float
    y: float
    radius: int
    color: str
    partido_codigo: str


class ParliamentArc(DashboardCard):
    """Representa ParliamentArc dentro del analizador electoral."""
    def __init__(self, master):
        """Ejecuta init dentro de ParliamentArc."""
        super().__init__(master, "Arco parlamentario", "350 escaños con atenuación de partidos no seleccionados")
        self.canvas = Canvas(self.body, height=500, bg=PALETA["fondo"], highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.footer = ctk.CTkLabel(self.body, text="", text_color=PALETA["subtexto"], font=("Segoe UI", 10))
        self.footer.pack(anchor="w", pady=(8, 0))
        self.tooltip = Tooltip(self)
        self.canvas.bind("<Motion>", self._on_motion)
        self.canvas.bind("<Leave>", self._on_leave)
        self._seat_items: list[tuple[int, SeatUnit]] = []
        self._summary: dict[str, int] = {}
        self._party_names: dict[str, str] = {}
        self._party_ideology: dict[str, str] = {}
        self._selected_codes: list[str] = []

    def draw(self, party_data: list[dict[str, object]], selected_codes: list[str]):
        """Ejecuta draw dentro de ParliamentArc."""
        self.canvas.delete("all")
        self._seat_items.clear()
        self._summary = {}
        self._party_names = {}
        self._party_ideology = {}
        self._selected_codes = list(selected_codes)
        self.tooltip.hide()
        self.canvas.update_idletasks()
        width = max(self.canvas.winfo_width(), 860)
        height = max(self.canvas.winfo_height(), 500)
        center_x = width / 2
        center_y = height - 24
        horizontal_limit = max(150, (width / 2) - 28)
        vertical_limit = max(180, height - 52)
        outer_radius = min(horizontal_limit, vertical_limit)
        row_radii = [outer_radius * factor for factor in (0.34, 0.50, 0.66, 0.82, 0.98)]
        seats_per_row = [38, 54, 72, 86, 100]
        dot_radius = max(4, min(8, int(min(width, height) * 0.0125)))

        expanded: list[tuple[str, str]] = []
        for party in party_data:
            codigo = str(party["codigo"])
            self._summary[codigo] = int(party["escanos"])
            self._party_names[codigo] = str(party.get("nombre") or codigo)
            self._party_ideology[codigo] = str(party.get("ideologia") or "Territorial")
            expanded.extend([(codigo, str(party["color"]))] * int(party["escanos"]))
        while len(expanded) < 350:
            expanded.append(("", PALETA["gris_claro"]))

        seat_index = 0
        for radius, count in zip(row_radii, seats_per_row):
            for position in range(count):
                if seat_index >= 350:
                    break
                angle = 180 - (180 / max(1, count - 1)) * position
                radians = math.radians(angle)
                x = center_x + radius * math.cos(radians)
                y = center_y - radius * math.sin(radians)
                codigo, color = expanded[seat_index]
                draw_color = color if (not selected_codes or codigo in selected_codes) else PALETA["gris_claro"]
                item = self.canvas.create_oval(
                    x - dot_radius,
                    y - dot_radius,
                    x + dot_radius,
                    y + dot_radius,
                    fill=draw_color,
                    outline=PALETA["fondo"],
                )
                self._seat_items.append((item, SeatUnit(x, y, dot_radius, color, codigo)))
                seat_index += 1
        self._reset_footer()

    def _reset_footer(self):
        """Ejecuta reset footer dentro de ParliamentArc."""
        self.footer.configure(
            text=(
                f"Selección activa: {' + '.join(self._selected_codes)} · Pasa el ratón por cada escaño para ver su partido."
                if self._selected_codes
                else "Pasa el ratón por cada escaño para ver a qué partido pertenece."
            )
        )

    def _on_leave(self, _event):
        """Ejecuta on leave dentro de ParliamentArc."""
        self.tooltip.hide()
        self._reset_footer()

    def _on_motion(self, event):
        """Ejecuta on motion dentro de ParliamentArc."""
        for item_id, seat in self._seat_items:
            x1, y1, x2, y2 = self.canvas.coords(item_id)
            if x1 <= event.x <= x2 and y1 <= event.y <= y2 and seat.partido_codigo:
                escanos = self._summary.get(seat.partido_codigo, 0)
                partido_nombre = self._party_names.get(seat.partido_codigo, seat.partido_codigo)
                percentage = escanos / 350 * 100 if escanos else 0.0
                ideologia = self._party_ideology.get(seat.partido_codigo, "Territorial")
                self.footer.configure(text=f"{seat.partido_codigo} · {ideologia} · {escanos} escaños · {percentage:.1f}%")
                tooltip_text = f"{seat.partido_codigo}\n{partido_nombre}\n{ideologia}\n{escanos} escaños"
                self.tooltip.show(event.x, event.y, tooltip_text)
                return
        self.tooltip.hide()
        self._reset_footer()


class SpainMapPanel(DashboardCard):
    """Representa SpainMapPanel dentro del analizador electoral."""
    def __init__(self, master, title: str, subtitle: str, callback):
        """Ejecuta init dentro de SpainMapPanel."""
        super().__init__(master, title, subtitle)
        self.callback = callback
        self.mode = "comunidad"
        self.selected_name: str | None = None
        self.highlight_names: set[str] = set()
        self.heat_values: dict[str, float] = {}
        self.tooltip = Tooltip(self)
        self.svg_path = SVG_MAP_PATH
        self.canvas = Canvas(self.body, height=520, bg=PALETA["fondo"], highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.footer = ctk.CTkLabel(
            self.body,
            text="Pasa el cursor por el mapa o selecciona una zona para ver el detalle.",
            text_color=PALETA["subtexto"],
            font=("Segoe UI", 10),
            justify="left",
            wraplength=900,
        )
        self.footer.pack(fill="x", pady=(8, 0))
        self.canvas.bind("<Button-1>", self._on_click)
        self.canvas.bind("<Motion>", self._on_motion)
        self.canvas.bind("<Leave>", lambda _event: self._reset_footer())
        self.canvas.bind("<Configure>", lambda _event: self.redraw())
        self._items: list[dict[str, object]] = []

    def configure_map(self, mode: str, selected_name: str | None, highlight_names: set[str] | None = None, heat_values: dict[str, float] | None = None):
        """Ejecuta configure map dentro de SpainMapPanel."""
        self.mode = mode
        self.selected_name = selected_name
        self.highlight_names = highlight_names or set()
        self.heat_values = heat_values or {}
        self.tooltip.hide()
        self.redraw()

    def redraw(self):
        """Ejecuta redraw dentro de SpainMapPanel."""
        self.tooltip.hide()
        self.canvas.delete("all")
        self._items.clear()
        shapes = list(load_spain_map_shapes(str(self.svg_path)))
        if not shapes:
            self._redraw_fallback()
            self._reset_footer()
            return
        view_x, view_y, view_width, view_height = SVG_VIEWBOX
        self.canvas.update_idletasks()
        canvas_width = max(self.canvas.winfo_width(), 860)
        canvas_height = max(self.canvas.winfo_height(), 520)
        margin_x = 18
        margin_y = 14
        scale = min((canvas_width - 2 * margin_x) / view_width, (canvas_height - 2 * margin_y) / view_height)
        offset_x = (canvas_width - view_width * scale) / 2
        offset_y = (canvas_height - view_height * scale) / 2
        max_heat = max(self.heat_values.values()) if self.heat_values else 0.0

        circle_shapes = []
        for shape in shapes:
            display_name = self._display_name(shape.province)
            if display_name in _SPECIAL_CIRCLE_REGIONS:
                circle_shapes.append((shape, display_name))
                continue
            fill = self._fill_for_region(display_name, max_heat)
            transformed: list[float] = []
            for px, py in shape.points:
                transformed.extend([offset_x + (px - view_x) * scale, offset_y + (py - view_y) * scale])
            item = self.canvas.create_polygon(
                transformed,
                fill=fill,
                outline=PALETA["pizarra"],
                width=1.2,
                smooth=False,
            )
            centroid_x = sum(transformed[::2]) / max(1, len(transformed[::2]))
            centroid_y = sum(transformed[1::2]) / max(1, len(transformed[1::2]))
            tooltip_name = shape.province if self.mode == "circunscripcion" else f"{display_name}\n{shape.province}"

            self._items.append({
                "id": item,
                "name": display_name,
                "province": shape.province,
                "tooltip": tooltip_name,
                "center": (centroid_x, centroid_y),
            })

        self._draw_special_circles(canvas_width, canvas_height, max_heat)

        if self.mode == "comunidad":
            self._draw_community_labels()
        self._reset_footer()

    def _display_name(self, province: str) -> str:
        """Ejecuta display name dentro de SpainMapPanel."""
        return province if self.mode == "circunscripcion" else _PROVINCE_TO_COMMUNITY.get(province, province)

    def _fill_for_region(self, display_name: str, max_heat: float) -> str:
        """Ejecuta fill for region dentro de SpainMapPanel."""
        fill = PALETA["gris_claro"]
        if display_name in self.highlight_names:
            fill = PALETA["amarillo"]
        if display_name == self.selected_name:
            fill = PALETA["petroleo"]
        elif max_heat > 0 and display_name in self.heat_values:
            intensity = self.heat_values[display_name] / max_heat
            fill = self._blend(PALETA["gris_claro"], PALETA["rojo"], intensity)
        return fill

    def _draw_special_circles(self, canvas_width: int, canvas_height: int, max_heat: float):
        """Ejecuta draw special circles dentro de SpainMapPanel."""
        radius = max(9, int(min(canvas_width, canvas_height) * 0.018))
        for name, (rx, ry) in _SPECIAL_CIRCLE_REGIONS.items():
            fill = self._fill_for_region(name, max_heat)
            x = int(canvas_width * rx)
            y = int(canvas_height * ry)
            item = self.canvas.create_oval(
                x - radius,
                y - radius,
                x + radius,
                y + radius,
                fill=fill,
                outline=PALETA["pizarra"],
                width=1.4,
            )
            label = "Ceuta" if "Ceuta" in name else "Melilla"
            self.canvas.create_text(x, y + radius + 12, text=label, fill=PALETA["texto"], font=("Segoe UI", 9, "bold"))
            self._items.append({
                "id": item,
                "name": name,
                "province": label,
                "tooltip": name if self.mode == "comunidad" else label,
                "center": (x, y),
            })

    def _draw_community_labels(self):
        """Ejecuta draw community labels dentro de SpainMapPanel."""
        grouped: dict[str, list[tuple[float, float]]] = {}
        for item in self._items:
            name = str(item["name"])
            if name in _SPECIAL_CIRCLE_REGIONS:
                continue
            grouped.setdefault(name, []).append(item["center"])
        labels_to_draw = set()
        if self.selected_name:
            labels_to_draw.add(self.selected_name)
        if len(self.highlight_names) <= 10:
            labels_to_draw.update(self.highlight_names)
        if not labels_to_draw and self.canvas.winfo_width() >= 1080:
            labels_to_draw.update(grouped.keys())
        for name, points in grouped.items():
            if name in {"Canarias", "Illes Balears", "Ciudad de Ceuta", "Ciudad de Melilla"}:
                continue
            if labels_to_draw and name not in labels_to_draw:
                continue
            x = sum(point[0] for point in points) / len(points)
            y = sum(point[1] for point in points) / len(points)
            label = _COMMUNITY_LABELS.get(name, name)
            text_color = PALETA["fondo"] if name == self.selected_name else PALETA["texto"]
            self.canvas.create_text(
                x,
                y,
                text=label,
                fill=text_color,
                font=("Segoe UI", 8, "bold"),
                justify="center",
            )

    def _redraw_fallback(self):
        """Ejecuta redraw fallback dentro de SpainMapPanel."""
        regions = self._build_regions()
        cell = 24
        margin = 10
        max_heat = max(self.heat_values.values()) if self.heat_values else 0.0
        for region in regions:
            if region.name in _SPECIAL_CIRCLE_REGIONS:
                continue
            x1 = margin + region.x * cell
            y1 = margin + region.y * cell
            x2 = x1 + region.width * cell - 4
            y2 = y1 + region.height * cell - 4
            color = self._fill_for_region(region.name, max_heat)
            item = self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline=PALETA["pizarra"], width=1)
            text_color = PALETA["fondo"] if region.name == self.selected_name else PALETA["texto"]
            label = _COMMUNITY_LABELS.get(region.name, region.name) if self.mode == "comunidad" else region.name
            self.canvas.create_text((x1 + x2) / 2, (y1 + y2) / 2, text=label, fill=text_color, font=("Segoe UI", 8, "bold"), justify="center")
            self._items.append({"id": item, "name": region.name, "province": region.name, "tooltip": region.name, "center": ((x1 + x2) / 2, (y1 + y2) / 2)})
        self._draw_special_circles(max(self.canvas.winfo_width(), 680), max(self.canvas.winfo_height(), 460), max_heat)
        self._reset_footer()

    def _build_regions(self) -> list[MapRegion]:
        """Ejecuta build regions dentro de SpainMapPanel."""
        if self.mode == "circunscripcion":
            return [MapRegion(name=name, x=coords[0], y=coords[1]) for name, coords in _PROVINCE_LAYOUT.items()]
        grouped: dict[str, list[tuple[int, int]]] = {}
        for province, coords in _PROVINCE_LAYOUT.items():
            community = _PROVINCE_TO_COMMUNITY.get(province, province)
            grouped.setdefault(community, []).append(coords)
        output = []
        for community, points in grouped.items():
            xs = [point[0] for point in points]
            ys = [point[1] for point in points]
            output.append(MapRegion(community, min(xs), min(ys), max(xs) - min(xs) + 1, max(ys) - min(ys) + 1))
        return output

    def _on_click(self, event):
        """Ejecuta on click dentro de SpainMapPanel."""
        clicked_item = self._find_item(event.x, event.y)
        if clicked_item:
            self.callback(str(clicked_item["name"]))

    def _on_motion(self, event):
        """Ejecuta on motion dentro de SpainMapPanel."""
        item = self._find_item(event.x, event.y)
        if item is None:
            self.tooltip.hide()
            self._reset_footer()
            return
        text = str(item["tooltip"])
        if str(item["name"]) in self.heat_values:
            text += f"\n{self.heat_values[str(item['name'])]:.2f}"

        self.tooltip.show(event.x, event.y, text)
        province = str(item.get("province", ""))
        display_name = str(item.get("name", province))
        if self.mode == "circunscripcion":
            self.footer.configure(text=f"{province} · pulsa para fijar la selección")
        else:
            self.footer.configure(text=f"{display_name} · pulsa para fijar la selección")

    def _find_item(self, x: int, y: int) -> dict[str, object] | None:
        """Ejecuta find item dentro de SpainMapPanel."""
        current = self.canvas.find_overlapping(x, y, x, y)
        if not current:
            return None
        topmost = current[-1]
        for item in self._items:
            if item["id"] == topmost:
                return item
        return None

    def _reset_footer(self):
        """Ejecuta reset footer dentro de SpainMapPanel."""
        if self.selected_name:
            self.footer.configure(text=f"Selección activa: {self.selected_name}")
        elif self.highlight_names:
            self.footer.configure(text=f"{len(self.highlight_names)} zonas activas en el mapa")
        else:
            self.footer.configure(text="Pasa el cursor por el mapa o selecciona una zona para ver el detalle.")

    def _blend(self, c1: str, c2: str, factor: float) -> str:
        """Ejecuta blend dentro de SpainMapPanel."""
        factor = max(0.0, min(1.0, factor))
        r1, g1, b1 = ImageColor.getrgb(c1)
        r2, g2, b2 = ImageColor.getrgb(c2)
        r = int(r1 + (r2 - r1) * factor)
        g = int(g1 + (g2 - g1) * factor)
        b = int(b1 + (b2 - b1) * factor)
        return f"#{r:02x}{g:02x}{b:02x}"

