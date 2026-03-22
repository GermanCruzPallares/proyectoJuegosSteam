import requests
import tkinter as tk
from tkinter import ttk, messagebox
import threading
import os
from dotenv import load_dotenv

def obtener_nombres_juegos(access_token):
    """Descarga la lista gigante de todos los nombres de juegos de Steam para mapear el ID al Nombre"""
    url = "https://api.steampowered.com/IStoreService/GetAppList/v1"
    apps_nombres = {}
    last_appid = 0
    have_more = True
    
    while have_more:
        params = {
            "access_token": access_token,
            "max_results": 50000,
            "last_appid": last_appid
        }
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json().get("response", {})
        apps = data.get("apps", [])
        
        for app in apps:
            apps_nombres[app["appid"]] = app["name"]
            
        have_more = data.get("have_more", False)
        last_appid = data.get("last_appid", last_appid)
        
    return apps_nombres

def obtener_juegos_steam(access_token, family_groupid=0, include_own="true"):
    """
    Obtiene juegos del usuario.
    Si include_own="true", trae los Propios + Compartidos.
    Si include_own="false", trae SOLO los Compartidos.
    """
    url = "https://api.steampowered.com/IFamilyGroupsService/GetSharedLibraryApps/v1/"
    params = {
        "access_token": access_token,
        "family_groupid": family_groupid,
        "include_own": include_own,
        "include_excluded": "true",
        "include_free": "true",
        "include_non_games": "false" # Puedes cambiarlo a true si te interesan los programas/tools
    }

    response = requests.get(url, params=params)
    response.raise_for_status() 
    return response.json().get("response", {}).get("apps", [])

class SteamGamesApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Steam Games & Family Sharing Viewer")
        self.root.geometry("850x600")
        
        style = ttk.Style()
        style.configure("TButton", padding=6, relief="flat", background="#ccc")
        style.configure("TLabel", font=("Arial", 10))
        
        frame_config = ttk.Frame(root, padding="10")
        frame_config.pack(fill=tk.X)
        
        ttk.Label(frame_config, text="Access Token:").pack(side=tk.LEFT, padx=(0, 5))
        
        self.token_entry = ttk.Entry(frame_config, width=60)
        self.token_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        
        # Cargar variables locales del archivo .env
        load_dotenv()
        token_guardado = os.getenv("STEAM_ACCESS_TOKEN", "")
        if token_guardado:
            self.token_entry.insert(0, token_guardado)
        
        self.btn_cargar = ttk.Button(frame_config, text="Cargar Juegos", command=self.iniciar_carga)
        self.btn_cargar.pack(side=tk.LEFT)
        
        self.btn_copiar = ttk.Button(frame_config, text="Copiar Lista", command=self.copiar_portapapeles)
        self.btn_copiar.pack(side=tk.LEFT, padx=(5, 0))
        
        frame_tabla = ttk.Frame(root, padding="10")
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
        
        self.tree.pack(fill=tk.BOTH, expand=True)
        
        self.status_var = tk.StringVar(value="Listo. Haz clic en Cargar Juegos usando tu token.")
        self.status_label = ttk.Label(root, textvariable=self.status_var, padding="5")
        self.status_label.pack(side=tk.BOTTOM, fill=tk.X)
        self.nombres_cache = {}

    def ordenar_columna(self, col, reverse):
        """Permite ordenar las columnas del treeview al darles clic"""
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
            messagebox.showinfo("Vacío", "Aún no hay juegos en la lista para copiar. Cárgalos primero.")
            return
            
        texto_copiar = "AppID\tNombre del Juego\tLicencia\n"
        for item in self.tree.get_children():
            valores = self.tree.item(item)['values']
            texto_copiar += f"{valores[0]}\t{valores[1]}\t{valores[2]}\n"
            
        self.root.clipboard_clear()
        self.root.clipboard_append(texto_copiar)
        self.root.update()
        
        messagebox.showinfo("Copiado", "¡Toda la lista de juegos se ha copiado al portapapeles! Ya puedes pegarla en Excel, Bloc de notas, etc.")

    def iniciar_carga(self):
        token = self.token_entry.get().strip()
        if not token:
            messagebox.showwarning("Falta Token", "Por favor, introduce tu Access Token de Steam.")
            return
            
        self.btn_cargar.config(state=tk.DISABLED)
        self.status_var.set("Descargando base de datos de nombres de Steam (1/3). Esto puede tardar unos segundos...")
        self.tree.delete(*self.tree.get_children())
        
        hilo = threading.Thread(target=self.cargar_datos, args=(token,))
        hilo.daemon = True
        hilo.start()
        
    def cargar_datos(self, token):
        try:
            # 1. Obtenemos el diccionario con todos los nombres de Steam (solo una vez)
            if not self.nombres_cache:
                self.nombres_cache = obtener_nombres_juegos(token)
            
            # 2. Obtenemos TODOS los juegos (Propios + Familia)
            self.root.after(0, lambda: self.status_var.set("Descargando la biblioteca entera (2/3)..."))
            juegos_todos = obtener_juegos_steam(token, 0, include_own="true")
            
            # 3. Obtenemos SOLO los de la familia para poder distinguirlos
            self.root.after(0, lambda: self.status_var.set("Descargando juegos separados (3/3)..."))
            juegos_compartidos = obtener_juegos_steam(token, 0, include_own="false")
            
            # Extraemos un set con los AppIDs que son compartidos por otras personas
            appids_compartidos = {j["appid"] for j in juegos_compartidos}
            
            # Procesamos todos los resultados
            resultados = []
            for j in juegos_todos:
                appid = j["appid"]
                # Buscamos el nombre del juego en nuestra caché, o ponemos Desconocido
                nombre = self.nombres_cache.get(appid, f"Juego Desconocido ({appid})")
                
                # Determinamos la propiedad
                if appid in appids_compartidos:
                    tipo = "Familiar/Compartido"
                else:
                    tipo = "Propio"
                    
                resultados.append((appid, nombre, tipo))
                
            self.root.after(0, self.mostrar_juegos, resultados)
                
        except requests.exceptions.HTTPError as e:
            if e.response.status_code in [401, 403]:
                msg = "Token de acceso inválido o caducado. Puede que Steam lo haya regenerado."
            else:
                msg = f"Error HTTP de Steam: {e}"
            self.root.after(0, self.mostrar_error, msg)
        except Exception as e:
            self.root.after(0, self.mostrar_error, f"Error: {str(e)}")
            
    def mostrar_juegos(self, resultados):
        self.status_var.set(f"✅ Carga completa: {len(resultados)} juegos encontrados.")
        self.btn_cargar.config(state=tk.NORMAL)
        
        # Insertar los registros en la tabla
        for r in resultados:
            self.tree.insert("", tk.END, values=r)
            
    def mostrar_error(self, mensaje):
        self.status_var.set("❌ Error al cargar.")
        self.btn_cargar.config(state=tk.NORMAL)
        messagebox.showerror("Error", mensaje)

if __name__ == "__main__":
    root = tk.Tk()
    app = SteamGamesApp(root)
    root.mainloop()
