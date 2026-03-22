import requests
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
import os
import json
import base64
from dotenv import load_dotenv
from google import genai

NOMBRES_HERRAMIENTAS_COMUNES = {
    90: "Half-Life Dedicated Server", 205: "Source Dedicated Server", 211: "Source SDK",
    215: "Source SDK Base 2006", 218: "Source SDK Base 2007", 219: "Half-Life 2: Deathmatch Dedicated Server",
    310: "Source SDK Base 2004", 340: "Half-Life 2: Lost Coast (Promo/Beta)", 380: "Half-Life 2: Ep One Dedicated Server",
    410: "Half-Life 2: Ep Two Dedicated Server", 420: "Half-Life 2: Episode Two", 480: "Spacewar (SDK Test)",
    513: "Left 4 Dead Dedicated Server", 563: "Left 4 Dead 2 Dedicated Server", 629: "Portal 2 Education Beta",
    635: "Portal 2 Authoring Tools", 640: "Portal 2 Dedicated Server", 644: "Portal 2 Beta",
    740: "CS:GO Dedicated Server", 745: "CS:GO SDK", 1007: "Call of Duty: World at War Beta",
    1213: "Call of Duty: Black Ops (Mac)", 1273: "Call of Duty: Black Ops Beta", 1840: "Source Filmmaker",
    4270: "Left 4 Dead 2 Beta", 4940: "Left 4 Dead 2 Beta Dedicated Server"
}

def obtener_propios_con_playtime(access_token):
    """Returns (nombres_dict, playtime_dict) from the player's owned games."""
    try:
        partes = access_token.split('.')
        if len(partes) < 2: return {}, {}
        payload = partes[1] + '=' * (-len(partes[1]) % 4)
        steamid = json.loads(base64.b64decode(payload)).get('sub')
        if not steamid: return {}, {}
        url = "https://api.steampowered.com/IPlayerService/GetOwnedGames/v1/"
        params = {
            "access_token": access_token,
            "steamid": steamid,
            "include_appinfo": "true",
            "include_played_free_games": "true"
        }
        res = requests.get(url, params=params)
        res.raise_for_status()
        juegos = res.json().get('response', {}).get('games', [])
        nombres = {j['appid']: j['name'] for j in juegos if 'name' in j}
        playtime = {j['appid']: j.get('playtime_forever', 0) for j in juegos}
        return nombres, playtime
    except Exception as e:
        print("Aviso: No se pudo obtener datos del jugador:", e)
        return {}, {}

def obtener_nombres_juegos(access_token):
    url = "https://api.steampowered.com/IStoreService/GetAppList/v1"
    apps_nombres = {}
    last_appid = 0
    have_more = True
    
    while have_more:
        params = {"access_token": access_token, "max_results": 50000, "last_appid": last_appid}
        res = requests.get(url, params=params)
        res.raise_for_status()
        data = res.json().get("response", {})
        for app in data.get("apps", []):
            apps_nombres[app["appid"]] = app["name"]
        have_more = data.get("have_more", False)
        last_appid = data.get("last_appid", last_appid)
        
    return apps_nombres

def obtener_juegos_steam(access_token, family_groupid=0, include_own="true"):
    url = "https://api.steampowered.com/IFamilyGroupsService/GetSharedLibraryApps/v1/"
    params = {
        "access_token": access_token,
        "family_groupid": family_groupid,
        "include_own": include_own,
        "include_excluded": "true",
        "include_free": "true",
        "include_non_games": "true" 
    }
    response = requests.get(url, params=params)
    response.raise_for_status() 
    return response.json().get("response", {}).get("apps", [])

class SteamGamesApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Steam Games & Family Sharing Viewer")
        self.root.geometry("1000x700") 
        
        style = ttk.Style()
        style.configure("TButton", padding=6, relief="flat")
        style.configure("TLabel", font=("Arial", 10))

        frame_config = ttk.Frame(root, padding="10")
        frame_config.pack(fill=tk.X)

        frame_steam = ttk.Frame(frame_config)
        frame_steam.pack(fill=tk.X, pady=(0, 5))
        ttk.Label(frame_steam, text="Steam Token:").pack(side=tk.LEFT, padx=(0, 5))
        self.token_entry = ttk.Entry(frame_steam, width=50)
        self.token_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        load_dotenv()
        token_guardado = os.getenv("STEAM_ACCESS_TOKEN", "")
        if token_guardado:
            self.token_entry.insert(0, token_guardado)
        self.btn_cargar = ttk.Button(frame_steam, text="Cargar Juegos", command=self.iniciar_carga)
        self.btn_cargar.pack(side=tk.LEFT)
        self.btn_copiar = ttk.Button(frame_steam, text="Copiar Lista", command=self.copiar_portapapeles)
        self.btn_copiar.pack(side=tk.LEFT, padx=(5, 0))
        self.btn_guardar_txt = ttk.Button(frame_steam, text="Guardar en TXT", command=self.guardar_txt)
        self.btn_guardar_txt.pack(side=tk.LEFT, padx=(5, 0))

        frame_ia = ttk.Frame(frame_config)
        frame_ia.pack(fill=tk.X)
        ttk.Label(frame_ia, text="Gemini API Key:").pack(side=tk.LEFT, padx=(0, 5))
        self.gemini_entry = ttk.Entry(frame_ia, width=50, show="*")
        self.gemini_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        gemini_guardado = os.getenv("GEMINI_API_KEY", "")
        if gemini_guardado:
            self.gemini_entry.insert(0, gemini_guardado)
        self.btn_gemini = ttk.Button(frame_ia, text="Recomendar (Gemini)", command=self.recomendar_gemini)
        self.btn_gemini.pack(side=tk.LEFT, padx=(5, 0))
        self.btn_guardar_keys = ttk.Button(frame_ia, text="Guardar Keys", command=self.guardar_keys_env)
        self.btn_guardar_keys.pack(side=tk.LEFT, padx=(5, 0))

        frame_igdb = ttk.Frame(frame_config)
        frame_igdb.pack(fill=tk.X, pady=(3, 0))
        ttk.Label(frame_igdb, text="IGDB Client ID:").pack(side=tk.LEFT, padx=(0, 5))
        self.igdb_id_entry = ttk.Entry(frame_igdb, width=28, show="*")
        self.igdb_id_entry.pack(side=tk.LEFT, padx=(0, 5))
        igdb_id_guardado = os.getenv("IGDB_CLIENT_ID", "")
        if igdb_id_guardado:
            self.igdb_id_entry.insert(0, igdb_id_guardado)
        ttk.Label(frame_igdb, text="Secret:").pack(side=tk.LEFT, padx=(0, 5))
        self.igdb_secret_entry = ttk.Entry(frame_igdb, width=28, show="*")
        self.igdb_secret_entry.pack(side=tk.LEFT, padx=(0, 5))
        igdb_secret_guardado = os.getenv("IGDB_CLIENT_SECRET", "")
        if igdb_secret_guardado:
            self.igdb_secret_entry.insert(0, igdb_secret_guardado)
        self.btn_igdb = ttk.Button(frame_igdb, text="Recomendar (IGDB)", command=self.recomendar_igdb)
        self.btn_igdb.pack(side=tk.LEFT, padx=(5, 0))
        ttk.Label(frame_igdb, text="(twitch.tv/console -> App -> OAuth redirect: http://localhost)", foreground="gray").pack(side=tk.LEFT, padx=(5, 0))

        frame_filtro = ttk.Frame(root, padding="0 5 10 5")
        frame_filtro.pack(fill=tk.X)
        ttk.Label(frame_filtro, text="Buscar:").pack(side=tk.LEFT, padx=(10, 5))
        self.entry_filtro = ttk.Entry(frame_filtro)
        self.entry_filtro.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        self.entry_filtro.bind("<KeyRelease>", lambda e: self.aplicar_filtro())
        self.mostrar_ocultos_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(frame_filtro, text="Servidores/Ocultos", variable=self.mostrar_ocultos_var, command=self.aplicar_filtro).pack(side=tk.RIGHT)
        self.solo_favoritos_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(frame_filtro, text="Solo Favoritos", variable=self.solo_favoritos_var, command=self.aplicar_filtro).pack(side=tk.RIGHT, padx=(0, 5))

        frame_tabla = ttk.Frame(root, padding="10 0 10 10")
        frame_tabla.pack(fill=tk.BOTH, expand=True)
        scroll = ttk.Scrollbar(frame_tabla)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree = ttk.Treeview(frame_tabla, columns=("AppID", "Nombre", "Tipo"), show="headings", yscrollcommand=scroll.set)
        scroll.config(command=self.tree.yview)
        self.tree.heading("AppID", text="AppID", command=lambda: self.ordenar_columna("AppID", False))
        self.tree.heading("Nombre", text="Nombre del Juego", command=lambda: self.ordenar_columna("Nombre", False))
        self.tree.heading("Tipo", text="Licencia", command=lambda: self.ordenar_columna("Tipo", False))
        self.tree.column("AppID", width=100, anchor=tk.CENTER)
        self.tree.column("Nombre", width=550, anchor=tk.W)
        self.tree.column("Tipo", width=150, anchor=tk.CENTER)
        self.tree.tag_configure("fav", background="#fff3cd", foreground="#5a4000")
        self.tree.pack(fill=tk.BOTH, expand=True)
        self.tree.bind("<Button-3>", self._menu_contextual)

        self.status_var = tk.StringVar(value="Listo. Carga tus juegos o haz clic derecho sobre uno.")
        ttk.Label(root, textvariable=self.status_var, padding="5").pack(side=tk.BOTTOM, fill=tk.X)

        self.nombres_cache = {}
        self.todos_los_juegos_cargados = []
        self.favoritos = self._cargar_favoritos()

    def _cargar_favoritos(self):
        try:
            if os.path.exists("favoritos.json"):
                with open("favoritos.json", "r", encoding="utf-8") as f:
                    return set(json.load(f))
        except Exception:
            pass
        return set()

    def _guardar_favoritos(self):
        try:
            with open("favoritos.json", "w", encoding="utf-8") as f:
                json.dump(list(self.favoritos), f, ensure_ascii=False, indent=2)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar favoritos:\n{e}")

    def _toggle_favorito(self):
        seleccionados = self.tree.selection()
        if not seleccionados:
            return
        for item in seleccionados:
            appid = int(self.tree.item(item)["values"][0])
            if appid in self.favoritos:
                self.favoritos.discard(appid)
            else:
                self.favoritos.add(appid)
        self._guardar_favoritos()
        self.aplicar_filtro()

    def _menu_contextual(self, event):
        row = self.tree.identify_row(event.y)
        if not row:
            return
        self.tree.selection_set(row)
        menu = tk.Menu(self.root, tearoff=0)
        appid = int(self.tree.item(row)["values"][0])
        es_fav = appid in self.favoritos
        menu.add_command(label="Recomendar similar a este", command=self._recomendar_desde_menu)
        menu.add_separator()
        menu.add_command(
            label="Quitar de Favoritos" if es_fav else "Marcar como Favorito",
            command=self._toggle_favorito
        )
        menu.tk_popup(event.x_root, event.y_root)

    def _recomendar_desde_menu(self):
        seleccionados = self.tree.selection()
        if not seleccionados:
            return
        nombre = self.tree.item(seleccionados[0])["values"][1]
        self.recomendar_gemini(juego_rapido=nombre)

    def guardar_keys_env(self):
        steam_token = self.token_entry.get().strip()
        gemini_key = self.gemini_entry.get().strip()
        igdb_id = self.igdb_id_entry.get().strip()
        igdb_secret = self.igdb_secret_entry.get().strip()
        try:
            env_path = ".env"
            lineas = []
            if os.path.exists(env_path):
                with open(env_path, "r", encoding="utf-8") as f:
                    lineas = f.readlines()
            flags = {"STEAM_ACCESS_TOKEN": False, "GEMINI_API_KEY": False,
                     "IGDB_CLIENT_ID": False, "IGDB_CLIENT_SECRET": False}
            nuevas_lineas = []
            vals = {"STEAM_ACCESS_TOKEN": steam_token, "GEMINI_API_KEY": gemini_key,
                    "IGDB_CLIENT_ID": igdb_id, "IGDB_CLIENT_SECRET": igdb_secret}
            for linea in lineas:
                matched = False
                for key in flags:
                    if linea.startswith(f"{key}="):
                        nuevas_lineas.append(f"{key}={vals[key]}\n")
                        flags[key] = True
                        matched = True
                        break
                if not matched:
                    if not linea.endswith('\n'):
                        linea += '\n'
                    nuevas_lineas.append(linea)
            for key, val in vals.items():
                if not flags[key] and val:
                    nuevas_lineas.append(f"{key}={val}\n")
            with open(env_path, "w", encoding="utf-8") as f:
                f.writelines(nuevas_lineas)
            messagebox.showinfo("Guardado", "Claves guardadas en .env")
        except Exception as e:
            messagebox.showerror("Error", f"Fallo al guardar:\n{e}")

    def recomendar_gemini(self, juego_rapido=None):
        if not getattr(self, 'todos_los_juegos_cargados', []):
            messagebox.showinfo("Libreria Vacia", "Pulsa 'Cargar Juegos' primero.")
            return

        api_key = self.gemini_entry.get().strip()
        if not api_key:
            messagebox.showwarning("Falta Clave Gemini", "Introduce tu Gemini API Key en el recuadro superior.")
            return

        self.btn_gemini.config(state=tk.DISABLED)

        ventana_ia = tk.Toplevel(self.root)
        titulo = f"Recomendar similar a: {juego_rapido}" if juego_rapido else "Recomendador Asistido por Gemini"
        ventana_ia.title(titulo)
        ventana_ia.geometry("780x700")

        lf_filtros = ttk.LabelFrame(ventana_ia, text="Filtros", padding=10)
        lf_filtros.pack(fill=tk.X, padx=15, pady=(15, 0))

        f_precio_mod = ttk.Frame(lf_filtros)
        f_precio_mod.pack(fill=tk.X, pady=5)
        ttk.Label(f_precio_mod, text="Precio (EUR):").pack(side=tk.LEFT, padx=(0, 5))
        ttk.Label(f_precio_mod, text="Min").pack(side=tk.LEFT)
        var_min = tk.StringVar(value="")
        ttk.Entry(f_precio_mod, textvariable=var_min, width=5).pack(side=tk.LEFT, padx=(2, 10))
        ttk.Label(f_precio_mod, text="Max").pack(side=tk.LEFT)
        var_max = tk.StringVar(value="")
        ttk.Entry(f_precio_mod, textvariable=var_max, width=5).pack(side=tk.LEFT, padx=(2, 20))
        ttk.Label(f_precio_mod, text="Modalidad:").pack(side=tk.LEFT, padx=(0, 5))
        var_solo = tk.BooleanVar(value=False)
        var_online = tk.BooleanVar(value=False)
        ttk.Checkbutton(f_precio_mod, text="Solo", variable=var_solo).pack(side=tk.LEFT, padx=2)
        ttk.Checkbutton(f_precio_mod, text="Online", variable=var_online).pack(side=tk.LEFT, padx=2)

        f_cat = ttk.Frame(lf_filtros)
        f_cat.pack(fill=tk.X, pady=5)
        ttk.Label(f_cat, text="Categorias:").pack(side=tk.LEFT, padx=(0, 10))
        var_accion = tk.BooleanVar(value=False)
        var_terror = tk.BooleanVar(value=False)
        var_chill = tk.BooleanVar(value=False)
        var_rpg = tk.BooleanVar(value=False)
        var_estrategia = tk.BooleanVar(value=False)
        ttk.Checkbutton(f_cat, text="Accion", variable=var_accion).pack(side=tk.LEFT, padx=2)
        ttk.Checkbutton(f_cat, text="Terror", variable=var_terror).pack(side=tk.LEFT, padx=2)
        ttk.Checkbutton(f_cat, text="Chill", variable=var_chill).pack(side=tk.LEFT, padx=2)
        ttk.Checkbutton(f_cat, text="RPG", variable=var_rpg).pack(side=tk.LEFT, padx=2)
        ttk.Checkbutton(f_cat, text="Estrategia", variable=var_estrategia).pack(side=tk.LEFT, padx=2)

        lf_info = "Basar recomendacion en (opcional — click para seleccionar, Ctrl+click para varios)"
        lf_sel = ttk.LabelFrame(ventana_ia, text=lf_info, padding=10)
        lf_sel.pack(fill=tk.BOTH, padx=15, pady=(8, 0))

        f_busq = ttk.Frame(lf_sel)
        f_busq.pack(fill=tk.X, pady=(0, 4))
        ttk.Label(f_busq, text="Buscar:").pack(side=tk.LEFT, padx=(0, 5))
        var_busq = tk.StringVar()
        ttk.Entry(f_busq, textvariable=var_busq).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        lbl_sel_count = ttk.Label(f_busq, text="0 seleccionados", foreground="gray")
        lbl_sel_count.pack(side=tk.LEFT)

        f_acciones = ttk.Frame(lf_sel)
        f_acciones.pack(fill=tk.X, pady=(0, 5))

        playtime = getattr(self, 'playtime_dict', {})
        todos_nombres = sorted([j["nombre"] for j in self.todos_los_juegos_cargados if not j["es_oculto"]])
        name_to_appid = {j["nombre"]: j["appid"] for j in self.todos_los_juegos_cargados if not j["es_oculto"]}

        top_jugados_nombres = [
            j["nombre"] for j in sorted(
                [j for j in self.todos_los_juegos_cargados if not j["es_oculto"] and playtime.get(j["appid"], 0) > 30],
                key=lambda j: playtime.get(j["appid"], 0), reverse=True
            )[:15]
        ]

        var_lista = tk.StringVar(value=todos_nombres)
        lb_juegos = tk.Listbox(lf_sel, listvariable=var_lista, selectmode=tk.MULTIPLE,
                               height=8, exportselection=False, activestyle="dotbox")
        lb_scroll = ttk.Scrollbar(lf_sel, orient=tk.VERTICAL, command=lb_juegos.yview)
        lb_juegos.config(yscrollcommand=lb_scroll.set)
        lb_juegos.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        lb_scroll.pack(side=tk.LEFT, fill=tk.Y)

        def actualizar_contador(event=None):
            n = len(lb_juegos.curselection())
            lbl_sel_count.config(text=f"{n} seleccionado(s)", foreground="#1a7a1a" if n else "gray")

        lb_juegos.bind("<<ListboxSelect>>", actualizar_contador)

        def sel_top_jugados():
            lb_juegos.selection_clear(0, tk.END)
            for i, nombre in enumerate(list(var_lista.get())):
                if nombre in top_jugados_nombres:
                    lb_juegos.selection_set(i)
            actualizar_contador()

        def sel_favoritos():
            lb_juegos.selection_clear(0, tk.END)
            for i, nombre in enumerate(list(var_lista.get())):
                appid = name_to_appid.get(nombre)
                if appid in self.favoritos:
                    lb_juegos.selection_set(i)
            actualizar_contador()

        def limpiar_sel():
            lb_juegos.selection_clear(0, tk.END)
            actualizar_contador()

        ttk.Button(f_acciones, text="Top jugados", command=sel_top_jugados).pack(side=tk.LEFT, padx=(0, 4))
        ttk.Button(f_acciones, text="Favoritos", command=sel_favoritos).pack(side=tk.LEFT, padx=(0, 4))
        ttk.Button(f_acciones, text="Limpiar", command=limpiar_sel).pack(side=tk.LEFT)

        def filtrar_lista(*args):
            prev_sel = [lb_juegos.get(i) for i in lb_juegos.curselection()]
            texto = var_busq.get().lower()
            filtrados = [n for n in todos_nombres if texto in n.lower()]
            var_lista.set(filtrados)
            nombres_visibles = list(var_lista.get())
            for i, nombre in enumerate(nombres_visibles):
                if nombre in prev_sel:
                    lb_juegos.selection_set(i)
            actualizar_contador()

        var_busq.trace_add("write", filtrar_lista)

        def auto_select():
            nombres_visibles = list(var_lista.get())
            for i, nombre in enumerate(nombres_visibles):
                appid = name_to_appid.get(nombre)
                if juego_rapido and nombre == juego_rapido:
                    lb_juegos.selection_set(i)
                elif not juego_rapido and appid in self.favoritos:
                    lb_juegos.selection_set(i)
            actualizar_contador()

        ventana_ia.after(50, auto_select)

        f_btn = ttk.Frame(lf_filtros)
        f_btn.pack(fill=tk.X, pady=(5, 0))
        btn_generar = ttk.Button(f_btn, text="Generar Recomendacion")
        btn_generar.pack(side=tk.RIGHT)

        texto_ia = tk.Text(ventana_ia, wrap=tk.WORD, font=("Arial", 11), padx=15, pady=15)
        texto_ia.pack(fill=tk.BOTH, expand=True, pady=10, padx=15)
        texto_ia.insert(tk.END, "Configura los filtros y pulsa 'Generar Recomendacion'.\n")
        texto_ia.config(state=tk.DISABLED)

        def iniciar_generacion():
            btn_generar.config(state=tk.DISABLED)
            texto_ia.config(state=tk.NORMAL)
            texto_ia.delete("1.0", tk.END)
            texto_ia.insert(tk.END, "Conectando con Gemini...\n\n")
            texto_ia.config(state=tk.DISABLED)

            sel_indices = lb_juegos.curselection()
            nombres_visibles = list(var_lista.get())
            juegos_base = [nombres_visibles[i] for i in sel_indices] if sel_indices else None

            filtros_dict = {
                "min": var_min.get().strip(),
                "max": var_max.get().strip(),
                "solo": var_solo.get(),
                "online": var_online.get(),
                "accion": var_accion.get(),
                "terror": var_terror.get(),
                "chill": var_chill.get(),
                "rpg": var_rpg.get(),
                "estrategia": var_estrategia.get()
            }
            threading.Thread(target=self._hilo_gemini, args=(api_key, texto_ia, filtros_dict, btn_generar, juegos_base), daemon=True).start()

        btn_generar.config(command=iniciar_generacion)
        ventana_ia.protocol("WM_DELETE_WINDOW", lambda: (self.btn_gemini.config(state=tk.NORMAL), ventana_ia.destroy()))


    def _hilo_gemini(self, api_key, texto_ui, f_dict, btn_generar, juegos_base=None):
        try:
            client = genai.Client(api_key=api_key)

            # All visible game names (for the "do not repeat" list)
            nombres = [j["nombre"] for j in self.todos_los_juegos_cargados if not j["es_oculto"]]
            lista_texto = ", ".join(nombres[:500])

            # Build filters text
            restricciones = []
            if f_dict.get("min") or f_dict.get("max"):
                precio_txt = "Precio"
                if f_dict.get("min"): precio_txt += f" desde {f_dict['min']}EUR"
                if f_dict.get("max"): precio_txt += f" hasta {f_dict['max']}EUR"
                restricciones.append(precio_txt)
            mod = []
            if f_dict.get("solo"): mod.append("Un Jugador")
            if f_dict.get("online"): mod.append("Multijugador Online")
            if mod: restricciones.append("Modalidad: " + " o ".join(mod))
            cat = []
            if f_dict.get("accion"): cat.append("Accion")
            if f_dict.get("terror"): cat.append("Terror")
            if f_dict.get("chill"): cat.append("Chill/Relajante")
            if f_dict.get("rpg"): cat.append("RPG")
            if f_dict.get("estrategia"): cat.append("Estrategia")
            if cat: restricciones.append("Generos: " + ", ".join(cat))
            filtros_texto = ""
            if restricciones:
                filtros_texto = "\nRequisitos que DEBES cumplir:\n" + "\n".join(f"- {r}" for r in restricciones)

            # Build taste context
            if juegos_base:
                lista_sel = ", ".join(juegos_base)
                contexto_gustos = (
                    f"El usuario ha seleccionado como referencia ESTOS juegos concretos: {lista_sel}\n"
                    f"Analiza que tienen en comun (mecanicas, genero, tono, ritmo) y recomienda algo con ese mismo espiritu."
                )
            else:
                # Use playtime as primary signal
                playtime = getattr(self, 'playtime_dict', {})
                juegos_con_tiempo = [
                    j for j in self.todos_los_juegos_cargados
                    if not j["es_oculto"] and playtime.get(j["appid"], 0) > 30
                ]
                juegos_con_tiempo.sort(key=lambda j: playtime.get(j["appid"], 0), reverse=True)
                top_jugados = juegos_con_tiempo[:25]

                favoritos_nombres = [
                    j["nombre"] for j in self.todos_los_juegos_cargados
                    if j["appid"] in self.favoritos and not j["es_oculto"]
                ]

                contexto_partes = []
                if top_jugados:
                    top_str = ", ".join(
                        f"{j['nombre']} ({playtime.get(j['appid'], 0) // 60}h)"
                        for j in top_jugados
                    )
                    contexto_partes.append(f"Sus juegos MAS JUGADOS (mayor peso en la recomendacion):\n{top_str}")
                if favoritos_nombres:
                    contexto_partes.append(f"Juegos que ha marcado como FAVORITOS personales:\n{', '.join(favoritos_nombres)}")
                if not contexto_partes:
                    contexto_partes.append(f"Su biblioteca completa de Steam:\n{lista_texto}")

                contexto_gustos = "\n\n".join(contexto_partes)
                contexto_gustos += (
                    "\n\nAnaliza el perfil de este jugador: generos dominantes, "
                    "mecanicas preferidas (combate, exploration, construccion...), "
                    "ritmo (frenético vs tranquilo), tono (serio, humor, oscuro)."
                )

            prompt = f"""Eres un experto mundial en videojuegos de PC con acceso a Steam.

{contexto_gustos}

TAREA: Recomienda EXACTAMENTE 10 juegos que NO esten ya en su biblioteca:
{lista_texto}
{filtros_texto}

REQUISITOS DE CALIDAD:
- Solo juegos REALES disponibles en Steam hoy en 2025.
- Precio real en euros (aproximado si no lo sabes exacto).
- Reviews de Steam: Positivas o superior obligatorio.
- Deben encajar DE VERDAD con el perfil del jugador, no hacer recomendaciones genericas o de los juegos mas vendidos.
- Variedad: no pongas todos del mismo genero.

FORMATO OBLIGATORIO (una linea por juego, sin introduccion ni conclusion):
Nombre - XX.XX€ - razon breve (max 5 palabras)

Responde SOLO con las 10 lineas. Sin numeracion. Sin texto extra."""

            modelos_a_probar = [
                'gemini-2.0-flash',
                'gemini-2.5-flash',
                'gemini-1.5-pro',
                'gemini-1.5-flash'
            ]

            response = None
            last_error = None
            for modelo in modelos_a_probar:
                try:
                    response = client.models.generate_content(model=modelo, contents=prompt)
                    break
                except Exception as e:
                    err_str = str(e)
                    if "404" in err_str or "not found" in err_str.lower() or "429" in err_str or "quota" in err_str.lower():
                        last_error = e
                        continue
                    else:
                        raise e

            if not response:
                raise Exception(f"Todos los modelos fallaron o alcanzaron el limite de cuota. Ultimo error: {str(last_error)}")

            texto_final = response.text.strip()

        except Exception as e:
            texto_final = f"Error: {str(e)}"

        def refresh_ui():
            try:
                texto_ui.config(state=tk.NORMAL)
                texto_ui.delete("1.0", tk.END)
                texto_ui.insert(tk.END, texto_final)
                texto_ui.config(state=tk.DISABLED)
                self.btn_gemini.config(state=tk.NORMAL)
                btn_generar.config(state=tk.NORMAL)
            except:
                pass

        self.root.after(0, refresh_ui)


    def recomendar_igdb(self):
        if not getattr(self, 'todos_los_juegos_cargados', []):
            messagebox.showinfo("Libreria Vacia", "Pulsa 'Cargar Juegos' primero.")
            return
        client_id = self.igdb_id_entry.get().strip()
        client_secret = self.igdb_secret_entry.get().strip()
        if not client_id or not client_secret:
            messagebox.showwarning("Faltan credenciales IGDB",
                "Introduce tu IGDB Client ID y Client Secret.\n"
                "Obtenlos gratis en dev.twitch.tv/console (crea una App, OAuth redirect: http://localhost).")
            return

        self.btn_igdb.config(state=tk.DISABLED)
        ventana = tk.Toplevel(self.root)
        ventana.title("Recomendaciones IGDB")
        ventana.geometry("750x520")

        ttk.Label(ventana, text="Analizando perfil de juego con IGDB...", padding=10).pack(fill=tk.X)
        texto = tk.Text(ventana, wrap=tk.WORD, font=("Consolas", 10), padx=12, pady=10)
        texto.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        texto.insert(tk.END, "Autenticando con Twitch...\n")
        texto.config(state=tk.DISABLED)

        ventana.protocol("WM_DELETE_WINDOW", lambda: (self.btn_igdb.config(state=tk.NORMAL), ventana.destroy()))
        threading.Thread(target=self._hilo_igdb, args=(client_id, client_secret, texto), daemon=True).start()

    def _hilo_igdb(self, client_id, client_secret, texto_ui):
        IGDB = "https://api.igdb.com/v4"
        nombres_bib = {j["nombre"].lower() for j in self.todos_los_juegos_cargados if not j["es_oculto"]}

        def set_text(msg):
            def _():
                try:
                    texto_ui.config(state=tk.NORMAL)
                    texto_ui.delete("1.0", tk.END)
                    texto_ui.insert(tk.END, msg)
                    texto_ui.config(state=tk.DISABLED)
                    self.btn_igdb.config(state=tk.NORMAL)
                except: pass
            self.root.after(0, _)

        def append_text(msg):
            def _():
                try:
                    texto_ui.config(state=tk.NORMAL)
                    texto_ui.insert(tk.END, msg)
                    texto_ui.config(state=tk.DISABLED)
                except: pass
            self.root.after(0, _)

        try:
            # 1. Auth
            token_res = requests.post(
                "https://id.twitch.tv/oauth2/token",
                params={"client_id": client_id, "client_secret": client_secret,
                        "grant_type": "client_credentials"}, timeout=8
            )
            token_res.raise_for_status()
            access_token = token_res.json()["access_token"]
            headers = {"Client-ID": client_id, "Authorization": f"Bearer {access_token}"}

            # 2. Get top played games
            playtime = getattr(self, 'playtime_dict', {})
            top_juegos = sorted(
                [j for j in self.todos_los_juegos_cargados
                 if not j["es_oculto"] and playtime.get(j["appid"], 0) > 60],
                key=lambda j: playtime.get(j["appid"], 0), reverse=True
            )[:8]
            if not top_juegos:
                top_juegos = [j for j in self.todos_los_juegos_cargados if not j["es_oculto"]][:8]

            append_text("Autenticado. Buscando tus juegos en IGDB:\n" +
                        "\n".join(f"  {j['nombre']} ({playtime.get(j['appid'],0)//60}h)" for j in top_juegos) +
                        "\n\n")

            # 3. Look each game up to collect genre IDs
            genre_counts = {}
            genre_names = {}
            for j in top_juegos:
                try:
                    name_escaped = j["nombre"].replace('"', '')
                    r = requests.post(f"{IGDB}/games", headers=headers,
                        data=f'search "{name_escaped}"; fields id,name,genres,platforms; where platforms = (6); limit 1;',
                        timeout=8)
                    r.raise_for_status()
                    res = r.json()
                    if res and res[0].get("genres"):
                        for gid in res[0]["genres"]:
                            genre_counts[gid] = genre_counts.get(gid, 0) + 1
                except: pass

            if not genre_counts:
                # Try without platform filter
                for j in top_juegos[:3]:
                    try:
                        name_escaped = j["nombre"].replace('"', '')
                        r = requests.post(f"{IGDB}/games", headers=headers,
                            data=f'search "{name_escaped}"; fields id,name,genres; limit 1;', timeout=8)
                        r.raise_for_status()
                        res = r.json()
                        if res and res[0].get("genres"):
                            for gid in res[0]["genres"]:
                                genre_counts[gid] = genre_counts.get(gid, 0) + 1
                    except: pass

            if not genre_counts:
                set_text("No se encontraron datos en IGDB. Verifica Client ID y Secret.")
                return

            # 4. Resolve genre names
            top_genre_ids = sorted(genre_counts, key=genre_counts.get, reverse=True)[:4]
            gids_str = ",".join(str(g) for g in top_genre_ids)
            r = requests.post(f"{IGDB}/genres", headers=headers,
                data=f"fields id,name; where id = ({gids_str}); limit 20;", timeout=8)
            r.raise_for_status()
            for g in r.json():
                genre_names[g["id"]] = g["name"]

            perfil_generos = ", ".join(genre_names.get(g, str(g)) for g in top_genre_ids)
            append_text(f"Perfil detectado: {perfil_generos}\n\nBuscando recomendaciones...\n")

            # 5. Query best games per top genre, merge results
            vistos = set()
            candidatos = []
            errores_query = []
            for gid in top_genre_ids[:3]:
                try:
                    rg = requests.post(f"{IGDB}/games", headers=headers,
                        data=(
                            f"fields name,genres,aggregated_rating,aggregated_rating_count,"
                            f"first_release_date,collection.name,platforms;"
                            f" where genres = ({gid})"
                            f" & aggregated_rating >= 60"
                            f" & version_parent = null;"
                            f" sort aggregated_rating desc;"
                            f" limit 500;"
                        ), timeout=15)
                    rg.raise_for_status()
                    data = rg.json()
                    if isinstance(data, list):
                        for g in data:
                            gname = g.get("name", "")
                            if gname and gname not in vistos:
                                vistos.add(gname)
                                # Only keep PC games (platform 6) or games with no platform info
                                plats = g.get("platforms", [])
                                if not plats or 6 in plats:
                                    candidatos.append(g)
                    elif isinstance(data, dict) and "message" in data:
                        errores_query.append(f"Genre {gid}: {data['message']}")
                except Exception as eq:
                    errores_query.append(f"Genre {gid}: {eq}")

            if errores_query:
                append_text(f"Avisos: {'; '.join(errores_query)}\n")

            # Sort merged candidates by rating
            candidatos.sort(key=lambda g: g.get("aggregated_rating", 0), reverse=True)

            # 6. Filter out owned games — fuzzy: ignore subtitle after ': '
            import datetime as _dt
            def normalizar(nombre):
                return nombre.lower().split(":")[0].split("–")[0].strip()

            nombres_bib_norm = {normalizar(n) for n in nombres_bib}

            recomendaciones = []
            filtrados_debug = 0
            for g in candidatos:
                nombre = g.get("name", "")
                if not nombre:
                    continue
                if normalizar(nombre) in nombres_bib_norm:
                    filtrados_debug += 1
                    continue
                rating = round(g.get("aggregated_rating", 0))
                count = g.get("aggregated_rating_count", 0)
                ts = g.get("first_release_date")
                year = str(_dt.datetime.utcfromtimestamp(ts).year) if ts else "?"
                g_genres = g.get("genres", [])
                generos = ", ".join(
                    genre_names.get(gid, "") for gid in (g_genres if isinstance(g_genres, list) else [])[:2]
                    if genre_names.get(gid)
                )
                coleccion = ""
                if g.get("collection") and isinstance(g["collection"], dict):
                    coleccion = f" [{g['collection']['name']}]"
                recomendaciones.append(
                    f"{nombre} ({year}){coleccion} — {rating}% — {generos}"
                )
                if len(recomendaciones) >= 12:
                    break

            if recomendaciones:
                texto_final = (
                    f"Perfil: {perfil_generos}\n"
                    f"Referencia: {len(top_juegos)} juegos mas jugados "
                    f"({filtrados_debug} candidatos ya en biblioteca, filtrados)\n"
                    f"{'─'*55}\n\n"
                    + "\n".join(recomendaciones)
                )
            else:
                texto_final = (
                    f"Candidatos totales: {len(candidatos)} | Ya tienes: {filtrados_debug}\n"
                    f"Perfil detectado: {perfil_generos}\n"
                    "Sin nuevos resultados. Prueba a reducir tu libreria o cambiar el perfil."
                )

        except Exception as e:
            texto_final = f"Error IGDB: {str(e)}"

        set_text(texto_final)


    def ordenar_columna(self, col, reverse):
        l = [(self.tree.set(k, col), k) for k in self.tree.get_children('')]
        try:
            l.sort(key=lambda t: int(t[0]), reverse=reverse)
        except ValueError:
            l.sort(reverse=reverse)
        for index, (val, k) in enumerate(l):
            self.tree.move(k, '', index)
        self.tree.heading(col, command=lambda: self.ordenar_columna(col, not reverse))

    def copiar_portapapeles(self):
        if not self.tree.get_children():
            messagebox.showinfo("Vacío", "Aún no hay juegos visibles.")
            return
        texto_copiar = "AppID\tNombre del Juego\tLicencia\n"
        for item in self.tree.get_children():
            v = self.tree.item(item)['values']
            texto_copiar += f"{v[0]}\t{v[1]}\t{v[2]}\n"
        self.root.clipboard_clear()
        self.root.clipboard_append(texto_copiar)
        self.root.update()
        messagebox.showinfo("Copiado", "¡Toda la lista visible se ha copiado al portapapeles!")

    def guardar_txt(self):
        if not self.tree.get_children():
            messagebox.showinfo("Vacío", "No hay juegos visibles para guardar en el archivo.")
            return
        filepath = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Archivos de Texto", "*.txt"), ("Todos los archivos", "*.*")], title="Guardar Lista")
        if not filepath: return
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write("AppID\tNombre del Juego\tLicencia\n")
                for item in self.tree.get_children():
                    v = self.tree.item(item)['values']
                    f.write(f"{v[0]}\t{v[1]}\t{v[2]}\n")
            messagebox.showinfo("Guardado", f"Tus juegos han sido guardados correctamente.")
        except Exception as e:
            messagebox.showerror("Error", f"Fallo al guardar:\n{e}")

    def iniciar_carga(self):
        token = self.token_entry.get().strip()
        if not token:
            messagebox.showwarning("Falta Token", "Por favor, introduce tu Access Token de Steam.")
            return
        self.btn_cargar.config(state=tk.DISABLED)
        self.status_var.set("Resolviendo identidades de AppIDs de Steam (1/3)...")
        self.tree.delete(*self.tree.get_children())
        self.todos_los_juegos_cargados.clear()
        threading.Thread(target=self.cargar_datos, args=(token,), daemon=True).start()
        
    def cargar_datos(self, token):
        try:
            self.root.after(0, lambda: self.status_var.set("Obteniendo datos del jugador y playtime (1/3)..."))
            nombres_propios, playtime_dict = obtener_propios_con_playtime(token)
            self.playtime_dict = playtime_dict

            if not self.nombres_cache:
                self.root.after(0, lambda: self.status_var.set("Descargando catalogo de Steam (2/3)..."))
                self.nombres_cache = obtener_nombres_juegos(token)
            self.nombres_cache.update(nombres_propios)

            self.root.after(0, lambda: self.status_var.set("Procesando biblioteca completa (3/3)..."))
            juegos_todos = obtener_juegos_steam(token, 0, include_own="true")
            appids_compartidos = {j["appid"] for j in obtener_juegos_steam(token, 0, include_own="false")}

            self.todos_los_juegos_cargados = []
            for j in juegos_todos:
                appid = j["appid"]
                nombre_real = self.nombres_cache.get(appid)
                es_oculto = not bool(nombre_real)
                nombre = nombre_real if nombre_real else NOMBRES_HERRAMIENTAS_COMUNES.get(appid, f"Juego Desconocido ({appid})")
                tipo = "Familiar/Compartido" if appid in appids_compartidos else "Propio"
                self.todos_los_juegos_cargados.append({
                    "appid": appid,
                    "nombre": nombre,
                    "tipo": tipo,
                    "es_oculto": es_oculto,
                    "playtime": playtime_dict.get(appid, 0)
                })
            self.root.after(0, self.aplicar_filtro)
        except requests.exceptions.HTTPError as e:
            msg = "Token invalido o caducado." if e.response.status_code in [401, 403] else f"Error HTTP de Steam: {e}"
            self.root.after(0, self.mostrar_error, msg)
        except Exception as e:
            self.root.after(0, self.mostrar_error, f"Error: {str(e)}")

    def aplicar_filtro(self):
        texto_busqueda = self.entry_filtro.get().strip().lower()
        mostrar_ocultos = self.mostrar_ocultos_var.get()
        solo_favs = self.solo_favoritos_var.get()
        self.tree.delete(*self.tree.get_children())
        count = 0
        for j in self.todos_los_juegos_cargados:
            if not mostrar_ocultos and j["es_oculto"]:
                continue
            if solo_favs and j["appid"] not in self.favoritos:
                continue
            if texto_busqueda and texto_busqueda not in j["nombre"].lower() and texto_busqueda not in str(j["appid"]):
                continue
            tags = ("fav",) if j["appid"] in self.favoritos else ()
            self.tree.insert("", tk.END, values=(j["appid"], j["nombre"], j["tipo"]), tags=tags)
            count += 1
        total = len(self.todos_los_juegos_cargados)
        estado = f"Carga completa: {count} juegos mostrados."
        if count < total:
            estado = f"Mostrando {count} de {total} juegos."
        if solo_favs:
            estado = f"Favoritos: {count} juego(s) marcado(s)."
        self.status_var.set(estado)
        self.btn_cargar.config(state=tk.NORMAL)

    def mostrar_error(self, mensaje):
        self.status_var.set("❌ Error al cargar.")
        self.btn_cargar.config(state=tk.NORMAL)
        messagebox.showerror("Error", mensaje)


if __name__ == "__main__":
    root = tk.Tk()
    app = SteamGamesApp(root)
    root.mainloop()
