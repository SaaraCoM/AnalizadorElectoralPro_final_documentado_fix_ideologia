"""Construcción de la interfaz principal y coordinación de todas las vistas del analizador."""

from __future__ import annotations

from pathlib import Path
from tkinter import StringVar

import customtkinter as ctk

from componentes import (
    AssetManager,
    AuditSemaphore,
    ChartPanel,
    CoalitionStateBadge,
    CombinationList,
    DashboardCard,
    DhondtTable,
    DropdownFilter,
    LastSeatCard,
    PALETA,
    ParliamentArc,
    PartyGridPanel,
    PartyLegend,
    PowerBar,
    RankingList,
    SpainMapPanel,
    RareStatsSlider,
    StickyControlBar,
    SubTabSwitch,
    TerritorialSlider,
    TopTabNav,
)


class HeaderBadge(ctk.CTkLabel):
    """Representa HeaderBadge dentro del analizador electoral."""
    def __init__(self, master, text: str, fg_color: str, text_color: str = PALETA["texto"]):
        """Ejecuta init dentro de HeaderBadge."""
        super().__init__(
            master,
            text=text,
            fg_color=fg_color,
            text_color=text_color,
            corner_radius=18,
            padx=16,
            pady=8,
            font=("Segoe UI", 11, "bold"),
        )


class MetricCard(ctk.CTkFrame):
    """Representa MetricCard dentro del analizador electoral."""
    def __init__(self, master, title: str, value: str = "", accent: str = PALETA["petroleo"]):
        """Ejecuta init dentro de MetricCard."""
        super().__init__(
            master,
            fg_color=PALETA["superficie"],
            corner_radius=18,
            border_width=1,
            border_color=PALETA["borde"],
        )
        strip = ctk.CTkFrame(self, width=8, fg_color=accent, corner_radius=10)
        strip.pack(side="left", fill="y", padx=(14, 10), pady=16)
        content = ctk.CTkFrame(self, fg_color="transparent")
        content.pack(side="left", fill="both", expand=True, pady=14, padx=(0, 14))
        self.title_label = ctk.CTkLabel(content, text=title, text_color=PALETA["subtexto"], font=("Segoe UI", 11, "bold"))
        self.title_label.pack(anchor="w")
        self.value_label = ctk.CTkLabel(content, text=value, text_color=PALETA["texto"], font=("Segoe UI", 18, "bold"))
        self.value_label.pack(anchor="w", pady=(2, 0))

    def set_value(self, value: str):
        """Ejecuta set value dentro de MetricCard."""
        self.value_label.configure(text=value)


class StaticMapCard(DashboardCard):
    """Representa StaticMapCard dentro del analizador electoral."""
    def __init__(self, master, title: str, subtitle: str, image_path: str | None = None):
        """Ejecuta init dentro de StaticMapCard."""
        super().__init__(master, title, subtitle)
        self.image_path = image_path
        self.image_label = ctk.CTkLabel(self.body, text="")
        self.image_label.pack(fill="both", expand=True)
        self.caption = ctk.CTkLabel(self.body, text="", text_color=PALETA["subtexto"], font=("Segoe UI", 10))
        self.caption.pack(anchor="w", pady=(8, 0))
        self._image_ref = None
        self.bind("<Configure>", self._on_resize)
        self.body.bind("<Configure>", self._on_resize)

    def _on_resize(self, _event=None):
        """Ejecuta on resize dentro de StaticMapCard."""
        self.render()

    def render(self, caption: str = ""):
        """Ejecuta render dentro de StaticMapCard."""
        self.caption.configure(text=caption)
        if not self.image_path or not Path(self.image_path).exists():
            self.image_label.configure(text="Mapa no disponible", text_color=PALETA["subtexto"])
            return
        width = max(260, self.body.winfo_width() - 12)
        height = max(220, self.body.winfo_height() - 36)
        size = (width, height)
        image = AssetManager.file_image("user-map", self.image_path, size)
        self._image_ref = image
        self.image_label.configure(image=image, text="")


class CascaronAplicacion(ctk.CTk):
    """Representa CascaronAplicacion dentro del analizador electoral."""
    def __init__(self):
        """Ejecuta init dentro de CascaronAplicacion."""
        super().__init__()
        self.title("Analizador Electoral Pro")
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        self.geometry(f"{max(1360, screen_w - 24)}x{max(900, screen_h - 64)}+0+0")
        self.minsize(1280, 860)
        self.configure(fg_color=PALETA["app_bg"])
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        self.after(80, self._maximize_window)

    def _maximize_window(self):
        """Ejecuta maximize window dentro de CascaronAplicacion."""
        try:
            self.state("zoomed")
            return
        except Exception:
            pass
        for method, value in ((self.attributes, ("-zoomed", True)), (self.wm_attributes, ("-zoomed", True))):
            try:
                method(*value)
                return
            except Exception:
                continue


class AplicacionAnalizadorElectoral(CascaronAplicacion):
    """Representa AplicacionAnalizadorElectoral dentro del analizador electoral."""
    def __init__(self, context: dict):
        """Ejecuta init dentro de AplicacionAnalizadorElectoral."""
        super().__init__()
        self.context = context
        self.eleccion = context["eleccion"]
        self.analytics = context["analytics"]
        self.dhondt = context["dhondt"]
        self.pactometro = context["pactometro"]
        self.chart_service = context["chart_service"]
        self.validation_issues = context.get("validation_issues", [])

        self.selected_parties: list[str] = []
        self.majority_var = ctk.IntVar(value=176)
        self.level_var = StringVar(value="Nacional")
        self.dashboard_mode = "votos"
        self.dashboard_selected_community = self.eleccion.nacion.comunidades[0].nombre
        self.dashboard_selected_circ = self.eleccion.circunscripciones[0].nombre
        self.dashboard_community_var = StringVar(value=self.dashboard_selected_community)
        self.dashboard_circ_var = StringVar(value=self.dashboard_selected_circ)
        self.current_circunscripcion = self.eleccion.circunscripciones[0].nombre
        self.participation_metric = "nulos"
        self.cera_metric = "proporcional"
        self.candidaturas_presence_value = 1
        self.candidaturas_map_mode = "circunscripcion"
        self.candidaturas_selected_party_code: str | None = None
        self.candidaturas_selected_region: str | None = None
        self.candidaturas_party_territories: dict[str, list[str]] = {}
        self.mockup_map_path = self._resolve_mockup_map_path()

        # Aquí se construye la interfaz principal y después se montan todas las vistas.
        self._build_layout()
        self._build_dashboard_view()
        self._build_participacion_view()
        self._build_dhondt_view()
        self._build_eficiencia_view()
        self._build_candidaturas_view()
        self._build_rarezas_view()
        self._build_pactometro_view()
        self.refresh_all_views()

    def _resolve_mockup_map_path(self) -> str | None:
        """Ejecuta resolve mockup map path dentro de AplicacionAnalizadorElectoral."""
        repo_root = Path(self.context["repo_root"])
        candidates = [
            repo_root / "assets" / "mapa_usuario_original.png",
            repo_root / "assets" / "figma" / "mapa_usuario_original.png",
            Path("/mnt/data/work/mockups/mapa_usuario_original.png"),
            Path("/mnt/data") / "mapa_usuario_original.png",
        ]
        for candidate in candidates:
            if candidate.exists():
                return str(candidate)
        return None

    def refresh_all_views(self):
        """Ejecuta refresh all views dentro de AplicacionAnalizadorElectoral."""
        self.refresh_dashboard()
        self.refresh_participacion()
        self.refresh_dhondt()
        self.refresh_eficiencia()
        self.refresh_candidaturas_presence(1)
        self.refresh_rarezas(10)
        self.refresh_pactometro()

    def _build_layout(self):
        """Ejecuta build layout dentro de AplicacionAnalizadorElectoral."""
        self.shell = ctk.CTkFrame(
            self,
            fg_color="#F4F6F8",
            corner_radius=0,
            border_width=0,
            border_color="#F4F6F8",
        )
        self.shell.pack(fill="both", expand=True, padx=0, pady=0)

        header = ctk.CTkFrame(self.shell, fg_color="transparent")
        header.pack(fill="x", padx=26, pady=(18, 8))
        left = ctk.CTkFrame(header, fg_color="transparent")
        left.pack(side="left", fill="both", expand=True)
        ctk.CTkLabel(left, text="Analizador Electoral Pro", font=("Segoe UI", 26, "bold"), text_color=PALETA["texto"]).pack(anchor="w")
        ctk.CTkLabel(
            left,
            text="UI desktop · CustomTkinter-first · Figma-ready",
            font=("Segoe UI", 12),
            text_color=PALETA["subtexto"],
        ).pack(anchor="w", pady=(2, 0))

        right = ctk.CTkFrame(header, fg_color="transparent")
        right.pack(side="right")
        HeaderBadge(right, "Congreso 350", PALETA["chip"], PALETA["pizarra"]).pack(side="left", padx=(0, 10))
        validation_text = "Validado" if not self.validation_issues else f"{len(self.validation_issues)} incidencias"
        validation_bg = "#D4EDF2" if not self.validation_issues else "#F8D7D9"
        validation_color = PALETA["petroleo"] if not self.validation_issues else PALETA["rojo"]
        HeaderBadge(right, validation_text, validation_bg, validation_color).pack(side="left", padx=(0, 10))
        HeaderBadge(right, "2026 UI Kit", "#F0E2B7", PALETA["naranja"]).pack(side="left")

        self.nav = TopTabNav(
            self.shell,
            ["Cuadro de Mando", "Participación", "D’Hondt", "Eficiencia", "Candidaturas", "Rarezas", "Pactómetro"],
            self._switch_tab,
            style="outline",
        )
        self.nav.pack(fill="x", padx=24, pady=(8, 10))

        self.content = ctk.CTkFrame(self.shell, fg_color="transparent")
        self.content.pack(fill="both", expand=True, padx=18, pady=(0, 12))
        self.views: list[ctk.CTkFrame] = []
        for _ in range(7):
            frame = ctk.CTkFrame(self.content, fg_color="transparent")
            frame.place(relx=0, rely=0, relwidth=1, relheight=1)
            self.views.append(frame)
        self._switch_tab(0)

    def _switch_tab(self, index: int):
        """Ejecuta switch tab dentro de AplicacionAnalizadorElectoral."""
        self.nav.set_active(index)
        for frame_index, frame in enumerate(self.views):
            if frame_index == index:
                frame.lift()
                frame.place_configure(relx=0.0)
            else:
                frame.place_configure(relx=1.0)

    def _section_title(self, master, title: str):
        """Ejecuta section title dentro de AplicacionAnalizadorElectoral."""
        ctk.CTkLabel(master, text=title, font=("Segoe UI", 18, "bold"), text_color=PALETA["texto"]).pack(anchor="w", pady=(0, 12))

    def _update_candidaturas_mode_buttons(self):
        """Ejecuta update candidaturas mode buttons dentro de AplicacionAnalizadorElectoral."""
        active_mode = self.candidaturas_map_mode
        buttons = [
            (self.candidaturas_mode_circ_btn, "circunscripcion"),
            (self.candidaturas_mode_com_btn, "comunidad"),
        ]
        for button, mode in buttons:
            is_active = active_mode == mode
            button.configure(
                fg_color=PALETA["petroleo"] if is_active else PALETA["chip"],
                hover_color=PALETA["petroleo"] if is_active else PALETA["superficie_2"],
                text_color=PALETA["fondo"] if is_active else PALETA["pizarra"],
                border_width=0 if is_active else 1,
                border_color=PALETA["petroleo"] if is_active else PALETA["borde"],
            )

    def _build_dashboard_view(self):
        """Ejecuta build dashboard view dentro de AplicacionAnalizadorElectoral."""
        view = self.views[0]
        controls = StickyControlBar(view)
        controls.pack(fill="x", pady=(0, 10))
        self.dashboard_subtabs = SubTabSwitch(controls, ["Resultados Votos", "Reparto Escaños"], self._on_dashboard_mode_change)
        self.dashboard_subtabs.pack(side="left")

        self._section_title(view, "Cuadro de Mando")

        top = ctk.CTkFrame(view, fg_color="transparent")
        top.pack(fill="x", pady=(0, 12))
        left_stats = ctk.CTkFrame(top, fg_color="transparent")
        left_stats.pack(side="left", fill="x", expand=True)
        self.dashboard_level_card = MetricCard(left_stats, "Nivel activo", accent="#238AA9")
        self.dashboard_level_card.pack(side="left", fill="x", expand=True, padx=(0, 12))
        self.dashboard_turnout_card = MetricCard(left_stats, "Participación", accent=PALETA["pizarra"])
        self.dashboard_turnout_card.pack(side="left", fill="x", expand=True, padx=(0, 12))
        self.dashboard_seats_card = MetricCard(left_stats, "Diputados", accent=PALETA["amarillo"])
        self.dashboard_seats_card.pack(side="left", fill="x", expand=True, padx=(0, 12))
        self.dashboard_parties_card = MetricCard(left_stats, "Partidos con escaño", accent=PALETA["rojo"])
        self.dashboard_parties_card.pack(side="left", fill="x", expand=True)

        right_controls = ctk.CTkFrame(top, fg_color="transparent")
        right_controls.pack(side="right", padx=(20, 0))
        ctk.CTkLabel(right_controls, text="Territorio", text_color=PALETA["subtexto"], font=("Segoe UI", 11)).pack(anchor="e", pady=(8, 6))
        self.dashboard_level = DropdownFilter(right_controls, ["Nacional", "Comunidad", "Circunscripción"], self.level_var, self._on_dashboard_level_change)
        self.dashboard_level.pack(anchor="e")
        community_names = [comunidad.nombre for comunidad in self.eleccion.nacion.comunidades]
        circ_names = [circ.nombre for circ in self.eleccion.circunscripciones]
        self.dashboard_community_filter = DropdownFilter(right_controls, community_names, self.dashboard_community_var, self._on_dashboard_community_change)
        self.dashboard_circ_filter = DropdownFilter(right_controls, circ_names, self.dashboard_circ_var, self._on_dashboard_circ_change)

        grid = ctk.CTkFrame(view, fg_color="transparent")
        grid.pack(fill="both", expand=True)
        grid.grid_columnconfigure(0, weight=1)
        grid.grid_columnconfigure(1, weight=1)
        grid.grid_rowconfigure(0, weight=1)
        self.pie_panel = ChartPanel(grid, "Distribución de voto", "Selector: Nacional · Comunidad · Circunscripción", legend_width=180)
        self.pie_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        self.bar_panel = ChartPanel(grid, "Comparativa por candidatura", "Mismo reparto que el donut en formato de barras", legend_width=0)
        self.bar_panel.grid(row=0, column=1, sticky="nsew")
        self._update_dashboard_filter_visibility()

    def _build_participacion_view(self):
        """Ejecuta build participacion view dentro de AplicacionAnalizadorElectoral."""
        view = self.views[1]
        controls = StickyControlBar(view)
        controls.pack(fill="x", pady=(0, 10))
        self.participation_tabs = SubTabSwitch(controls, ["Nulos y Blancos", "CERA"], self._on_participation_tab_change)
        self.participation_tabs.pack(side="left")
        self.participation_toggle = SubTabSwitch(controls, ["Ranking absoluto", "Proporcionalidad"], lambda index: self._on_cera_mode_change("Ranking absoluto" if index == 0 else "Proporcionalidad"))
        self.participation_toggle.pack(side="right")

        self._section_title(view, "Estadísticas de Participación y Votos Especiales")

        main = ctk.CTkFrame(view, fg_color="transparent")
        main.pack(fill="both", expand=True)
        self.invalid_votes_list = RankingList(main, "Votos no válidos · ranking", "Comunidades ordenadas por la métrica principal")
        self.invalid_votes_list.pack(side="left", fill="both", expand=True, padx=(0, 12))
        self.cera_list = RankingList(main, "Participación CERA", "Detalle complementario según el modo activo")
        self.cera_list.pack(side="left", fill="both", expand=True)

    def _build_dhondt_view(self):
        """Ejecuta build dhondt view dentro de AplicacionAnalizadorElectoral."""
        view = self.views[2]
        self._section_title(view, "Simulador y Regla D’Hondt")

        layout = ctk.CTkFrame(view, fg_color="transparent")
        layout.pack(fill="both", expand=True)
        layout.grid_columnconfigure(0, weight=2)
        layout.grid_columnconfigure(1, weight=4)
        layout.grid_columnconfigure(2, weight=2)
        layout.grid_rowconfigure(0, weight=1)

        left = ctk.CTkFrame(layout, fg_color="transparent")
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        center = ctk.CTkFrame(layout, fg_color="transparent")
        center.grid(row=0, column=1, sticky="nsew", padx=(0, 12))
        right = ctk.CTkFrame(layout, fg_color="transparent")
        right.grid(row=0, column=2, sticky="nsew")

        audit_card = DashboardCard(left, "Auditoría", "Coincidencia del reparto calculado con el Excel")
        audit_card.pack(fill="x")
        self.audit_semaphore = AuditSemaphore(audit_card.body)
        self.audit_semaphore.pack(fill="x")

        selector_card = DashboardCard(left, "Circunscripción", "Elige provincia para recalcular el reparto")
        selector_card.pack(fill="x", pady=(12, 0))
        self.dhondt_selector = DropdownFilter(selector_card.body, [circ.nombre for circ in self.eleccion.circunscripciones], StringVar(value=self.current_circunscripcion), self._on_select_circunscripcion)
        self.dhondt_selector.pack(fill="x")

        self.dhondt_table = DhondtTable(center)
        self.dhondt_table.pack(fill="both", expand=True)

        self.last_seat_card = LastSeatCard(right)
        self.last_seat_card.pack(fill="both", expand=True)

    def _build_eficiencia_view(self):
        """Ejecuta build eficiencia view dentro de AplicacionAnalizadorElectoral."""
        view = self.views[3]
        self._section_title(view, "Eficiencia del Voto")
        layout = ctk.CTkFrame(view, fg_color="transparent")
        layout.pack(fill="both", expand=True)

        left = ctk.CTkFrame(layout, fg_color="transparent")
        left.pack(side="left", fill="both", expand=True, padx=(0, 12))
        right = ctk.CTkFrame(layout, fg_color="transparent")
        right.pack(side="left", fill="both", expand=True)

        self.efficiency_ranking = RankingList(left, "Costo del escaño", "Ranking nacional por votos/diputado")
        self.efficiency_ranking.pack(fill="both", expand=True)

        self.no_rep_card = DashboardCard(right, "Partido más votado sin representación", "Mejor resultado extraparlamentario")
        self.no_rep_card.pack(fill="both", expand=True)
        self.no_rep_text = ctk.CTkTextbox(self.no_rep_card.body, fg_color=PALETA["superficie"], text_color=PALETA["texto"], border_width=0, wrap="word")
        self.no_rep_text.pack(fill="both", expand=True)

    def _flatten_panel(self, widget, header_pady=(0, 8), body_pady=(0, 0)):
        """Ejecuta flatten panel dentro de AplicacionAnalizadorElectoral."""
        try:
            widget.configure(fg_color="transparent", border_width=0, corner_radius=0)
        except Exception:
            return widget
        if hasattr(widget, "header"):
            widget.header.pack_configure(padx=0, pady=header_pady)
        if hasattr(widget, "body"):
            widget.body.pack_configure(padx=0, pady=body_pady)
        return widget

    def _on_presence_slider_change(self, value: float):
        """Ejecuta on presence slider change dentro de AplicacionAnalizadorElectoral."""
        integer_value = int(round(value))
        self.presence_value_label.configure(text=f"{integer_value} circunscripciones")
        self.refresh_candidaturas_presence(integer_value)

    def _on_rare_slider_change(self, value: float):
        """Ejecuta on rare slider change dentro de AplicacionAnalizadorElectoral."""
        integer_value = int(round(value))
        self.rare_value_label.configure(text=f"Top {integer_value}")
        self.refresh_rarezas(integer_value)

    def _build_candidaturas_view(self):
        """Ejecuta build candidaturas view dentro de AplicacionAnalizadorElectoral."""
        view = self.views[4]
        self._section_title(view, "Análisis de Candidaturas")

        stage = ctk.CTkFrame(view, fg_color="#F4F6F8", corner_radius=0, border_width=1, border_color=PALETA["pizarra"])
        stage.pack(fill="both", expand=True, padx=2, pady=(0, 4))
        stage.grid_columnconfigure(0, weight=30)
        stage.grid_columnconfigure(1, weight=70)
        stage.grid_rowconfigure(0, weight=0)
        stage.grid_rowconfigure(1, weight=1)

        sidebar = ctk.CTkFrame(stage, fg_color="transparent")
        sidebar.grid(row=0, column=0, rowspan=2, sticky="nsew", padx=(22, 18), pady=20)
        sidebar.grid_columnconfigure(0, weight=1)
        sidebar.grid_rowconfigure(3, weight=1)

        ctk.CTkLabel(sidebar, text="Presencia Territorial", font=("Georgia", 24, "bold"), text_color=PALETA["texto"]).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(sidebar, text="n circunscripciones", font=("Segoe UI", 15, "bold"), text_color=PALETA["texto"]).grid(row=1, column=0, sticky="w", pady=(16, 8))

        slider_row = ctk.CTkFrame(sidebar, fg_color="transparent")
        slider_row.grid(row=2, column=0, sticky="ew", pady=(0, 14))
        slider_row.grid_columnconfigure(0, weight=1)
        slider_row.grid_columnconfigure(1, weight=0)
        self.presence_slider = ctk.CTkSlider(
            slider_row,
            from_=1,
            to=52,
            number_of_steps=51,
            command=self._on_presence_slider_change,
            progress_color=PALETA["texto"],
            button_color=PALETA["texto"],
            button_hover_color=PALETA["pizarra"],
        )
        self.presence_slider.grid(row=0, column=0, sticky="ew", padx=(0, 14))
        self.presence_slider.set(1)
        self.presence_value_label = ctk.CTkLabel(slider_row, text="1 circunscripción", font=("Segoe UI", 13, "bold"), text_color=PALETA["texto"])
        self.presence_value_label.grid(row=0, column=1, sticky="e")

        self.presence_panel = PartyGridPanel(
            sidebar,
            "Candidaturas visibles",
            "Pulsa una candidatura para pintarla en el mapa",
        )
        self._flatten_panel(self.presence_panel, header_pady=(4, 6), body_pady=(0, 0))
        self.presence_panel.grid(row=3, column=0, sticky="nsew")
        try:
            self.presence_panel.scroll.configure(height=520)
        except Exception:
            pass

        right = ctk.CTkFrame(stage, fg_color="transparent")
        right.grid(row=0, column=1, rowspan=2, sticky="nsew", padx=(0, 22), pady=20)
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(1, weight=1)

        controls = ctk.CTkFrame(right, fg_color="transparent")
        controls.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        controls.grid_columnconfigure(0, weight=1)
        controls.grid_columnconfigure(1, weight=0)

        controls_left = ctk.CTkFrame(controls, fg_color="transparent")
        controls_left.grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(controls_left, text="Vista del mapa", font=("Segoe UI", 14, "bold"), text_color=PALETA["texto"]).pack(side="left", padx=(0, 12))
        self.candidaturas_mode_circ_btn = ctk.CTkButton(
            controls_left,
            text="Circunscripciones",
            height=40,
            width=150,
            corner_radius=14,
            fg_color=PALETA["chip"],
            hover_color=PALETA["superficie_2"],
            text_color=PALETA["pizarra"],
            font=("Segoe UI", 12, "bold"),
            command=lambda: self._on_candidaturas_map_mode_change(0),
        )
        self.candidaturas_mode_circ_btn.pack(side="left", padx=(0, 10))
        self.candidaturas_mode_com_btn = ctk.CTkButton(
            controls_left,
            text="CCAA",
            height=40,
            width=92,
            corner_radius=14,
            fg_color=PALETA["chip"],
            hover_color=PALETA["superficie_2"],
            text_color=PALETA["pizarra"],
            font=("Segoe UI", 12, "bold"),
            command=lambda: self._on_candidaturas_map_mode_change(1),
        )
        self.candidaturas_mode_com_btn.pack(side="left")

        self.candidaturas_map_reset = ctk.CTkButton(
            controls,
            text="Reiniciar selección",
            image=AssetManager.icon_image("reset", 18),
            compound="left",
            height=40,
            corner_radius=14,
            fg_color=PALETA["chip"],
            hover_color=PALETA["superficie_2"],
            text_color=PALETA["pizarra"],
            border_width=1,
            border_color=PALETA["borde"],
            font=("Segoe UI", 12, "bold"),
            command=self._reset_candidaturas_map_selection,
        )
        self.candidaturas_map_reset.grid(row=0, column=1, sticky="e")

        map_wrap = ctk.CTkFrame(right, fg_color="transparent")
        map_wrap.grid(row=1, column=0, sticky="nsew")
        map_wrap.grid_rowconfigure(0, weight=1)
        map_wrap.grid_rowconfigure(1, weight=0)
        map_wrap.grid_columnconfigure(0, weight=1)

        self.candidaturas_map = SpainMapPanel(
            map_wrap,
            "Mapa territorial",
            "Base gris y resaltado de la candidatura seleccionada",
            self._on_candidaturas_map_select,
        )
        self._flatten_panel(self.candidaturas_map, header_pady=(0, 8), body_pady=(0, 0))
        self.candidaturas_map.grid(row=0, column=0, sticky="nsew")
        try:
            self.candidaturas_map.canvas.configure(height=620)
        except Exception:
            pass

        self.candidaturas_map_detail = ctk.CTkLabel(
            map_wrap,
            text="",
            text_color=PALETA["subtexto"],
            justify="left",
            wraplength=860,
            font=("Segoe UI", 10),
        )
        self.candidaturas_map_detail.grid(row=1, column=0, sticky="ew", pady=(8, 0))
        self._update_candidaturas_mode_buttons()

    def _build_rarezas_view(self):
        """Ejecuta build rarezas view dentro de AplicacionAnalizadorElectoral."""
        view = self.views[5]
        self._section_title(view, "Rarezas estadísticas")

        top = ctk.CTkFrame(view, fg_color="transparent")
        top.pack(fill="x", pady=(0, 10))
        top.grid_columnconfigure(0, weight=1)
        top.grid_columnconfigure(1, weight=0)
        ctk.CTkLabel(top, text="Votos mínimos positivos", text_color=PALETA["subtexto"], font=("Segoe UI", 12, "bold")).grid(row=0, column=0, sticky="w")
        self.rare_value_label = ctk.CTkLabel(top, text="Top 10", font=("Segoe UI", 12, "bold"), text_color=PALETA["texto"])
        self.rare_value_label.grid(row=0, column=1, sticky="e")

        self.rare_slider = ctk.CTkSlider(
            view,
            from_=1,
            to=100,
            number_of_steps=99,
            command=self._on_rare_slider_change,
            progress_color=PALETA["petroleo"],
            button_color=PALETA["petroleo"],
            button_hover_color=PALETA["pizarra"],
        )
        self.rare_slider.pack(fill="x", pady=(0, 12))
        self.rare_slider.set(10)

        self.rare_panel = RankingList(view, "Ranking de rarezas", "Circunscripciones con resultados testimoniales pero positivos")
        self.rare_panel.pack(fill="both", expand=True)

    def _build_pactometro_view(self):
        """Ejecuta build pactometro view dentro de AplicacionAnalizadorElectoral."""
        view = self.views[6]
        self._section_title(view, "Pactómetro")

        stage = ctk.CTkFrame(view, fg_color="#F4F6F8", corner_radius=0, border_width=1, border_color=PALETA["pizarra"])
        stage.pack(fill="both", expand=True, padx=2, pady=(0, 4))
        stage.grid_columnconfigure(0, weight=68)
        stage.grid_columnconfigure(1, weight=32)
        stage.grid_rowconfigure(0, weight=0)
        stage.grid_rowconfigure(1, weight=0)
        stage.grid_rowconfigure(2, weight=1)
        stage.grid_rowconfigure(3, weight=0)

        top = ctk.CTkFrame(stage, fg_color="transparent")
        top.grid(row=0, column=0, columnspan=2, sticky="ew", padx=24, pady=(16, 10))
        top.grid_columnconfigure(0, weight=1)
        top.grid_columnconfigure(1, weight=0)
        ctk.CTkLabel(top, text="Mayoría objetivo", text_color=PALETA["subtexto"], font=("Segoe UI", 12, "bold")).grid(row=0, column=0, sticky="w")
        self.badge = CoalitionStateBadge(top, text="sin mayoría")
        self.badge.grid(row=0, column=1, sticky="e")

        control_band = ctk.CTkFrame(top, fg_color="transparent")
        control_band.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(8, 0))
        self.majority_slider = ctk.CTkSlider(
            control_band,
            from_=150,
            to=200,
            number_of_steps=50,
            variable=self.majority_var,
            command=self._on_majority_change,
            progress_color=PALETA["rojo"],
            button_color=PALETA["texto"],
            button_hover_color=PALETA["pizarra"],
        )
        self.majority_slider.pack(fill="x")

        self.power_bar = PowerBar(stage)
        self._flatten_panel(self.power_bar, header_pady=(0, 0), body_pady=(0, 0))
        try:
            self.power_bar.header.pack_forget()
        except Exception:
            pass
        self.power_bar.grid(row=1, column=0, columnspan=2, sticky="ew", padx=24, pady=(0, 12))
        try:
            self.power_bar.canvas.configure(height=110)
        except Exception:
            pass

        arc_area = ctk.CTkFrame(stage, fg_color="transparent")
        arc_area.grid(row=2, column=0, rowspan=2, sticky="nsew", padx=(24, 12), pady=(0, 12))
        arc_area.grid_rowconfigure(0, weight=1)
        arc_area.grid_columnconfigure(0, weight=1)

        self.parliament_arc = ParliamentArc(arc_area)
        self._flatten_panel(self.parliament_arc, header_pady=(0, 0), body_pady=(0, 0))
        try:
            self.parliament_arc.header.pack_forget()
        except Exception:
            pass
        self.parliament_arc.grid(row=0, column=0, sticky="nsew")
        try:
            self.parliament_arc.canvas.configure(height=560)
        except Exception:
            pass

        selector_area = ctk.CTkFrame(stage, fg_color="transparent")
        selector_area.grid(row=2, column=1, sticky="nsew", padx=(12, 24), pady=(0, 12))
        selector_area.grid_rowconfigure(0, weight=1)
        selector_area.grid_columnconfigure(0, weight=1)

        self.party_selector = PartyGridPanel(
            selector_area,
            "Selector de partidos",
            "Selecciona los partidos para construir la coalición",
        )
        self._flatten_panel(self.party_selector, header_pady=(0, 6), body_pady=(0, 0))
        self.party_selector.grid(row=0, column=0, sticky="nsew")
        try:
            self.party_selector.scroll.configure(height=360)
        except Exception:
            pass

        self.combination_list = CombinationList(stage, self._on_activate_combination)
        self._flatten_panel(self.combination_list, header_pady=(0, 4), body_pady=(0, 0))
        self.combination_list.grid(row=3, column=1, sticky="nsew", padx=(12, 24), pady=(0, 12))
        try:
            self.combination_list.list_frame.configure(height=160)
        except Exception:
            pass

    def _territorio_dashboard_actual(self):
        """Ejecuta territorio dashboard actual dentro de AplicacionAnalizadorElectoral."""
        level = self.level_var.get()
        if level == "Nacional":
            return self.eleccion.nacion
        if level == "Comunidad":
            for comunidad in self.eleccion.nacion.comunidades:
                if comunidad.nombre == self.dashboard_selected_community:
                    return comunidad
            return self.eleccion.nacion.comunidades[0]
        circ = self.eleccion.buscar_circunscripcion(self.dashboard_selected_circ)
        return circ if circ is not None else self.eleccion.circunscripciones[0]

    def _update_dashboard_filter_visibility(self):
        """Ejecuta update dashboard filter visibility dentro de AplicacionAnalizadorElectoral."""
        level = self.level_var.get()
        if level == "Comunidad":
            self.dashboard_circ_filter.pack_forget()
            if not self.dashboard_community_filter.winfo_manager():
                self.dashboard_community_filter.pack(anchor="e", pady=(8, 0))
        elif level == "Circunscripción":
            self.dashboard_community_filter.pack_forget()
            if not self.dashboard_circ_filter.winfo_manager():
                self.dashboard_circ_filter.pack(anchor="e", pady=(8, 0))
        else:
            self.dashboard_community_filter.pack_forget()
            self.dashboard_circ_filter.pack_forget()

    def _find_community_for_circ(self, circ_name: str) -> str | None:
        """Ejecuta find community for circ dentro de AplicacionAnalizadorElectoral."""
        circ = self.eleccion.buscar_circunscripcion(circ_name)
        if circ is None:
            return None
        return circ.comunidad_nombre or None

    def _on_dashboard_mode_change(self, index: int):
        """Ejecuta on dashboard mode change dentro de AplicacionAnalizadorElectoral."""
        self.dashboard_mode = "votos" if index == 0 else "escanos"
        self.refresh_dashboard()

    def _on_dashboard_level_change(self, value: str):
        """Ejecuta on dashboard level change dentro de AplicacionAnalizadorElectoral."""
        if value == "Comunidad":
            self.dashboard_selected_community = self.dashboard_community_var.get() or self.eleccion.nacion.comunidades[0].nombre
        elif value == "Circunscripción":
            self.dashboard_selected_circ = self.dashboard_circ_var.get() or self.eleccion.circunscripciones[0].nombre
        self._update_dashboard_filter_visibility()
        self.refresh_dashboard()

    def _on_dashboard_community_change(self, value: str):
        """Ejecuta on dashboard community change dentro de AplicacionAnalizadorElectoral."""
        self.dashboard_selected_community = value
        self.dashboard_community_var.set(value)
        self.refresh_dashboard()

    def _on_dashboard_circ_change(self, value: str):
        """Ejecuta on dashboard circ change dentro de AplicacionAnalizadorElectoral."""
        self.dashboard_selected_circ = value
        self.dashboard_circ_var.set(value)
        community = self._find_community_for_circ(value)
        if community:
            self.dashboard_selected_community = community
            self.dashboard_community_var.set(community)
        self.refresh_dashboard()

    def refresh_dashboard(self):
        """Ejecuta refresh dashboard dentro de AplicacionAnalizadorElectoral."""
        territorio = self._territorio_dashboard_actual()
        entries = self.chart_service.pie_dataset(territorio, self.dashboard_mode)
        value_label = "votos" if self.dashboard_mode == "votos" else "escaños"
        total_value = territorio.votos_candidaturas() if self.dashboard_mode == "votos" else territorio.total_diputados()
        top_entries = entries[:6]
        self.pie_panel.draw_donut(top_entries, value_label, total_value=total_value)

        if self.level_var.get() == "Nacional":
            level_text = "Nacional · España"
        elif self.level_var.get() == "Comunidad":
            level_text = f"Comunidad · {territorio.nombre}"
        else:
            level_text = f"Circunscripción · {territorio.nombre}"
        labels = [entry["codigo"] for entry in top_entries]
        values = [float(entry["porcentaje"]) for entry in top_entries]
        colors = [str(entry["color"]) for entry in top_entries]
        self.bar_panel.draw_bar(labels, values, colors, "%", orientation="vertical", annotate=True)

        self.dashboard_level_card.set_value(level_text)
        self.dashboard_turnout_card.set_value(f"{territorio.porcentaje_participacion() * 100:.1f} %")
        self.dashboard_seats_card.set_value(str(territorio.total_diputados()))
        parties_with_seats = sum(1 for resultado in territorio.iter_resultados() if resultado.diputados > 0)
        self.dashboard_parties_card.set_value(str(parties_with_seats))

    def _on_participation_tab_change(self, index: int):
        """Ejecuta on participation tab change dentro de AplicacionAnalizadorElectoral."""
        self.participation_metric = "nulos" if index == 0 else "cera"
        self.refresh_participacion()

    def _on_cera_mode_change(self, value: str):
        """Ejecuta on cera mode change dentro de AplicacionAnalizadorElectoral."""
        self.cera_metric = "absoluto" if value == "Ranking absoluto" else "proporcional"
        self.refresh_participacion()

    def refresh_participacion(self):
        """Ejecuta refresh participacion dentro de AplicacionAnalizadorElectoral."""
        rows_primary: list[dict[str, object]] = []
        rows_secondary: list[dict[str, object]] = []
        if self.participation_metric == "nulos":
            for territorio in self.analytics.top_nulos(list(self.eleccion.nacion.comunidades), 12):
                value = territorio.porcentaje_nulos() * 100
                rows_primary.append({"label": territorio.nombre, "value": f"{value:.1f}%", "subtext": "Voto nulo sobre total votantes", "accent": PALETA["rojo"]})
            for territorio in self.analytics.top_blancos(list(self.eleccion.nacion.comunidades), 12):
                value = territorio.porcentaje_blancos() * 100
                rows_secondary.append({"label": territorio.nombre, "value": f"{value:.1f}%", "subtext": "Voto blanco sobre total votantes", "accent": PALETA["amarillo"]})
        else:
            if self.cera_metric == "absoluto":
                comunidades = sorted(list(self.eleccion.nacion.comunidades), key=lambda item: item.censo_cera, reverse=True)[:12]
                for territorio in comunidades:
                    rows_primary.append({"label": territorio.nombre, "value": f"{territorio.censo_cera:,}".replace(",", "."), "subtext": "Censo CERA absoluto", "accent": PALETA["amarillo"]})
            else:
                for territorio in self.analytics.comunidades_mayor_cera_sobre_poblacion(self.eleccion, 12):
                    value = 0.0 if territorio.poblacion <= 0 else territorio.censo_cera / territorio.poblacion * 100
                    rows_primary.append({"label": territorio.nombre, "value": f"{value:.1f}%", "subtext": "Censo CERA sobre población", "accent": PALETA["petroleo"]})
            for territorio in self.analytics.top_participacion_cera(list(self.eleccion.nacion.comunidades), 12):
                value = territorio.porcentaje_participacion_cera() * 100
                rows_secondary.append({"label": territorio.nombre, "value": f"{value:.1f}%", "subtext": "Participación del electorado CERA", "accent": PALETA["verde"]})
        self.invalid_votes_list.set_rows(rows_primary)
        self.cera_list.set_rows(rows_secondary)

    def _on_select_circunscripcion(self, name: str):
        """Ejecuta on select circunscripcion dentro de AplicacionAnalizadorElectoral."""
        self.current_circunscripcion = name
        self.refresh_dhondt()

    def refresh_dhondt(self):
        """Ejecuta refresh dhondt dentro de AplicacionAnalizadorElectoral."""
        circ = self.eleccion.buscar_circunscripcion(self.current_circunscripcion)
        if circ is None:
            return
        coincide, calculado = self.dhondt.audit(circ)
        self.audit_semaphore.set_state("ok" if coincide else "error", "Reparto reproducido" if coincide else "Diferencia detectada")
        cocientes_por_partido = {codigo: valores for codigo, valores in self.dhondt.tabla_cocientes(circ)}
        rows = []
        codigos = set(calculado.keys())
        for resultado in circ.iter_resultados():
            codigos.add(resultado.partido.codigo)
        for codigo in sorted(codigos):
            resultado = circ.obtener_resultado(codigo)
            if resultado is None:
                continue
            cocientes = cocientes_por_partido.get(codigo, [])[: min(6, circ.escanos)]
            rows.append({
                "codigo": codigo,
                "oficial": resultado.diputados,
                "calculado": calculado.get(codigo, 0),
                "cocientes": ", ".join(f"{valor:.0f}" for valor in cocientes),
                "accent": PALETA["verde"] if resultado.diputados == calculado.get(codigo, 0) else PALETA["rojo"],
            })
        self.dhondt_table.set_rows(rows)
        audit = self.dhondt.last_seat_audit(circ)
        lines = [f"Provincia\n{audit.circunscripcion}", ""]
        if audit.ganador is not None:
            lines.append(f"Ganador\n{audit.ganador.partido.nombre} · cociente decisivo")
            lines.append(f"Votos: {audit.ganador.votos:,}".replace(",", "."))
        if audit.aspirante is not None:
            lines.append("")
            lines.append(f"Partido D\n{audit.aspirante.partido.codigo}")
            lines.append(f"Diferencia: {(audit.votos_para_cambio or 0):,} votos".replace(",", "."))
        if audit.votos_para_cambio is not None:
            lines.append("")
            lines.append(f"Umbral estimado\n≈ {audit.votos_para_cambio:,} votos".replace(",", "."))
        if audit.sorteo_necesario:
            lines.append("")
            lines.append("Empate perfecto: sería necesario sorteo.")
        self.last_seat_card.set_content("\n".join(lines))

    def refresh_eficiencia(self):
        """Ejecuta refresh eficiencia dentro de AplicacionAnalizadorElectoral."""
        rows = []
        for resultado in self.analytics.partidos_escanos_baratos(self.eleccion, 12):
            rows.append({
                "label": resultado.partido.codigo,
                "value": f"{resultado.votos_por_escano():,.0f}".replace(",", "."),
                "subtext": resultado.partido.nombre,
                "accent": resultado.partido.color,
            })
        self.efficiency_ranking.set_rows(rows)
        self.no_rep_text.delete("1.0", "end")
        info = self.analytics.partido_mas_votado_sin_escano(self.eleccion)
        if info is None:
            self.no_rep_text.insert("1.0", "No se detectaron partidos extraparlamentarios con votos positivos.")
            return
        circunscripcion, resultado = info
        self.no_rep_text.insert(
            "1.0",
            (
                f"{resultado.partido.codigo}\n\n"
                f"Partido\n{resultado.partido.nombre}\n\n"
                f"Provincia\n{circunscripcion.nombre}\n\n"
                f"Votos\n{resultado.votos:,}\n\n"
                f"Escaños\n{resultado.diputados}\n\n"
                f"Territorios\n{len(self.analytics.territorios_de_partido(self.eleccion, resultado.partido.codigo))} circunscripciones"
            ).replace(",", "."),
        )

    def _on_candidaturas_map_mode_change(self, index: int):
        """Ejecuta on candidaturas map mode change dentro de AplicacionAnalizadorElectoral."""
        self.candidaturas_map_mode = "circunscripcion" if index == 0 else "comunidad"
        self.candidaturas_selected_region = None
        self._update_candidaturas_mode_buttons()
        self._refresh_candidaturas_map()

    def _reset_candidaturas_map_selection(self):
        """Ejecuta reset candidaturas map selection dentro de AplicacionAnalizadorElectoral."""
        self.candidaturas_selected_party_code = None
        self.candidaturas_selected_region = None
        self.refresh_candidaturas_presence(self.candidaturas_presence_value)

    def _on_candidaturas_party_select(self, codigo: str):
        """Ejecuta on candidaturas party select dentro de AplicacionAnalizadorElectoral."""
        self.candidaturas_selected_party_code = codigo
        self.candidaturas_selected_region = None
        self.refresh_candidaturas_presence(self.candidaturas_presence_value)

    def _on_candidaturas_map_select(self, name: str):
        """Ejecuta on candidaturas map select dentro de AplicacionAnalizadorElectoral."""
        territorios = self.candidaturas_party_territories.get(self.candidaturas_selected_party_code or "", [])
        if self.candidaturas_map_mode == "circunscripcion":
            self.candidaturas_selected_region = name if name in territorios else None
        else:
            comunidades = {
                self._find_community_for_circ(circ)
                for circ in territorios
                if self._find_community_for_circ(circ)
            }
            self.candidaturas_selected_region = name if name in comunidades else None
        self._refresh_candidaturas_map()

    def _refresh_candidaturas_map(self):
        """Ejecuta refresh candidaturas map dentro de AplicacionAnalizadorElectoral."""
        partido_codigo = self.candidaturas_selected_party_code
        territorios = self.candidaturas_party_territories.get(partido_codigo or "", [])
        if not partido_codigo or not territorios:
            self.candidaturas_map.configure_map(mode=self.candidaturas_map_mode, selected_name=None, highlight_names=set())
            self.candidaturas_map_detail.configure(text="Selecciona una candidatura del bloque izquierdo para ver en color sus circunscripciones o comunidades.")
            return
        if self.candidaturas_map_mode == "circunscripcion":
            highlight_names = set(territorios)
            if self.candidaturas_selected_region not in highlight_names:
                self.candidaturas_selected_region = sorted(highlight_names)[0] if highlight_names else None
            self.candidaturas_map.configure_map(
                mode="circunscripcion",
                selected_name=self.candidaturas_selected_region,
                highlight_names=highlight_names,
            )
            detalle = [
                f"{partido_codigo} compite en {len(territorios)} circunscripciones.",
                f"Selección activa: {self.candidaturas_selected_region}" if self.candidaturas_selected_region else "Sin selección activa.",
                f"Muestra: {', '.join(territorios[:6])}{'…' if len(territorios) > 6 else ''}",
            ]
            self.candidaturas_map_detail.configure(text="\n".join(detalle))
            return
        highlighted_communities = {
            self._find_community_for_circ(circ)
            for circ in territorios
            if self._find_community_for_circ(circ)
        }
        if self.candidaturas_selected_region not in highlighted_communities:
            self.candidaturas_selected_region = sorted(highlighted_communities)[0] if highlighted_communities else None
        self.candidaturas_map.configure_map(
            mode="comunidad",
            selected_name=self.candidaturas_selected_region,
            highlight_names=highlighted_communities,
        )
        detalle = [
            f"{partido_codigo} compite en {len(highlighted_communities)} comunidades / ciudades autónomas.",
            f"Selección activa: {self.candidaturas_selected_region}" if self.candidaturas_selected_region else "Sin selección activa.",
            f"Cobertura: {', '.join(sorted(highlighted_communities)[:5])}{'…' if len(highlighted_communities) > 5 else ''}",
        ]
        self.candidaturas_map_detail.configure(text="\n".join(detalle))

    def refresh_candidaturas_presence(self, value: int):
        """Ejecuta refresh candidaturas presence dentro de AplicacionAnalizadorElectoral."""
        self.candidaturas_presence_value = int(value)
        if hasattr(self, "presence_value_label"):
            label = "circunscripción" if self.candidaturas_presence_value == 1 else "circunscripciones"
            self.presence_value_label.configure(text=f"{self.candidaturas_presence_value} {label}")
        if hasattr(self, "presence_slider"):
            try:
                self.presence_slider.set(self.candidaturas_presence_value)
            except Exception:
                pass
        detalle = self.analytics.presencia_exacta_detallada(self.eleccion, self.candidaturas_presence_value)
        self.candidaturas_party_territories = {partido.codigo: territorios for partido, territorios in detalle}
        available_codes = list(self.candidaturas_party_territories)
        if self.candidaturas_selected_party_code not in available_codes:
            self.candidaturas_selected_party_code = available_codes[0] if available_codes else None
            self.candidaturas_selected_region = None
        parties = []
        for partido, territorios in detalle:
            parties.append({
                "codigo": partido.codigo,
                "nombre": partido.nombre,
                "color": partido.color,
                "logo_path": partido.logo_path,
                "detail": f"{len(territorios)} circ. · {', '.join(territorios[:2])}{'…' if len(territorios) > 2 else ''}",
            })
        self.presence_panel.set_parties(
            parties,
            "No hay partidos presentes exactamente en ese número de circunscripciones.",
            on_select=self._on_candidaturas_party_select,
            selected_code=self.candidaturas_selected_party_code,
            columns=1,
            compact=True,
        )
        self._refresh_candidaturas_map()

    def refresh_rarezas(self, value: int):
        """Ejecuta refresh rarezas dentro de AplicacionAnalizadorElectoral."""
        if hasattr(self, "rare_value_label"):
            self.rare_value_label.configure(text=f"Top {int(value)}")
        if hasattr(self, "rare_slider"):
            try:
                self.rare_slider.set(int(value))
            except Exception:
                pass
        rare = self.analytics.parejas_menores_votos_positivos(self.eleccion, value)
        rows = []
        for circ, resultado in rare[: min(value, 18)]:
            rows.append({
                "label": f"{resultado.partido.codigo} · {circ.nombre}",
                "value": f"{resultado.votos:,}".replace(",", "."),
                "subtext": resultado.partido.nombre,
                "accent": resultado.partido.color,
            })
        self.rare_panel.set_rows(rows)

    def _on_majority_change(self, _value: float):
        """Ejecuta on majority change dentro de AplicacionAnalizadorElectoral."""
        self.refresh_pactometro()

    def _toggle_party(self, codigo: str):
        """Ejecuta toggle party dentro de AplicacionAnalizadorElectoral."""
        if codigo in self.selected_parties:
            self.selected_parties.remove(codigo)
        else:
            self.selected_parties.append(codigo)
        self.refresh_pactometro()

    def _on_activate_combination(self, combination):
        """Ejecuta on activate combination dentro de AplicacionAnalizadorElectoral."""
        self.selected_parties = list(combination.partidos)
        self.refresh_pactometro()

    def refresh_pactometro(self):
        """Ejecuta refresh pactometro dentro de AplicacionAnalizadorElectoral."""
        national_results = self.eleccion.resultados_nacionales_por_partido()
        ordered_results = sorted(list(national_results.values()), key=lambda item: item.diputados, reverse=True)
        majority = int(self.majority_var.get())
        combinations = self.pactometro.suggest(self.eleccion, self.selected_parties, majority)
        parties = []
        for result in ordered_results:
            if result.diputados <= 0:
                continue
            parties.append({
                "codigo": result.partido.codigo,
                "nombre": result.partido.nombre,
                "color": result.partido.color,
                "escanos": result.diputados,
                "logo_path": result.partido.logo_path,
                "detail": f"{result.diputados} escaños · {self.pactometro.etiqueta_ideologia(result.partido.codigo)}",
            })
        # Aquí se sincroniza el selector del pactómetro con escaños e ideología visible.
        self.party_selector.set_parties(
            parties,
            "No hay partidos con representación.",
            on_select=self._toggle_party,
            selected_codes=self.selected_parties,
            columns=2,
            compact=False,
            solid=True,
        )

        total = 0
        selected_segments: list[dict[str, object]] = []
        arc_data = []
        for result in ordered_results:
            if result.diputados <= 0:
                continue
            arc_data.append({
                "codigo": result.partido.codigo,
                "nombre": result.partido.nombre,
                "escanos": result.diputados,
                "color": result.partido.color,
                "ideologia": self.pactometro.etiqueta_ideologia(result.partido.codigo),
            })
        for codigo in self.selected_parties:
            result = national_results.get(codigo)
            if result is None:
                continue
            total += result.diputados
            selected_segments.append({
                "codigo": result.partido.codigo,
                "escanos": result.diputados,
                "color": result.partido.color,
            })
        state = self.pactometro.coalition_status(total, majority)
        self.badge.set_state(state)
        self.power_bar.draw(total, majority, selected_segments, state)
        self.parliament_arc.draw(arc_data, self.selected_parties)
        self.combination_list.set_rows(combinations)
