import customtkinter as ctk
from tkinter import colorchooser, messagebox
import colorsys
import json
import os
from datetime import datetime
import pyperclip  # pip install pyperclip (for copy to clipboard)

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

class AdvancedPaletteGenerator(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("AetherPalette • Advanced Color Palette Generator")
        self.geometry("1400x900")
        self.minsize(1200, 700)
        
        self.current_palette = []
        self.recent_palettes = []
        self.base_color = "#3B82F6"  # Default blue
        
        self.build_ui()
        self.generate_palette()  # Initial palette

    def build_ui(self):
        # ====================== HEADER ======================
        header = ctk.CTkFrame(self, height=60, fg_color="#111111")
        header.pack(fill="x", padx=20, pady=(20, 0))
        header.pack_propagate(False)
        
        ctk.CTkLabel(header, text="AetherPalette", font=ctk.CTkFont(size=24, weight="bold")).pack(side="left", padx=20)
        
        # Base Color Picker
        self.base_color_frame = ctk.CTkFrame(header, width=180, height=40, fg_color=self.base_color, corner_radius=8)
        self.base_color_frame.pack(side="left", padx=(40, 10))
        self.base_color_frame.pack_propagate(False)
        
        self.base_hex_label = ctk.CTkLabel(self.base_color_frame, text=self.base_color.upper(), 
                                         text_color="white", font=ctk.CTkFont(weight="bold"))
        self.base_hex_label.pack(expand=True)
        
        ctk.CTkButton(header, text="Change Base Color", width=160, height=40,
                     command=self.pick_base_color).pack(side="left", padx=10)
        
        # Palette Size
        ctk.CTkLabel(header, text="Palette Size:", font=ctk.CTkFont(size=14)).pack(side="left", padx=(40, 8))
        self.size_var = ctk.StringVar(value="5")
        size_menu = ctk.CTkOptionMenu(header, values=["3", "4", "5", "6", "7", "8", "10"], 
                                    variable=self.size_var, width=100, command=self.generate_palette)
        size_menu.pack(side="left")
        
        # Generate Button
        ctk.CTkButton(header, text="GENERATE PALETTE", width=200, height=40, 
                     fg_color="#22C55E", hover_color="#16A34A", font=ctk.CTkFont(weight="bold"),
                     command=self.generate_palette).pack(side="right", padx=20)

        # ====================== MAIN CONTENT ======================
        main = ctk.CTkFrame(self, fg_color="transparent")
        main.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Left Panel - Controls
        left = ctk.CTkFrame(main, width=320, corner_radius=16)
        left.pack(side="left", fill="y", padx=(0, 20))
        left.pack_propagate(False)
        
        ctk.CTkLabel(left, text="Color Harmonies", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=(20, 10))
        
        self.harmony_var = ctk.StringVar(value="Analogous")
        harmonies = [
            "Analogous", "Complementary", "Split Complementary", "Triadic",
            "Tetradic", "Square", "Monochromatic", "Shades", "Tints"
        ]
        
        for h in harmonies:
            btn = ctk.CTkRadioButton(left, text=h, variable=self.harmony_var, value=h,
                                   command=self.generate_palette)
            btn.pack(pady=4, padx=20, anchor="w")
        
        # Advanced Controls
        ctk.CTkLabel(left, text="Advanced Controls", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=(30, 10))
        
        # Saturation Boost
        ctk.CTkLabel(left, text="Saturation Boost").pack(anchor="w", padx=20)
        self.sat_slider = ctk.CTkSlider(left, from_=0, to=200, number_of_steps=20)
        self.sat_slider.set(100)
        self.sat_slider.pack(padx=20, fill="x")
        
        # Luminosity Range
        ctk.CTkLabel(left, text="Luminosity Range").pack(anchor="w", padx=20, pady=(15, 0))
        self.lum_slider = ctk.CTkSlider(left, from_=20, to=90, number_of_steps=14)
        self.lum_slider.set(50)
        self.lum_slider.pack(padx=20, fill="x")
        
        # Color Space
        ctk.CTkLabel(left, text="Color Space").pack(anchor="w", padx=20, pady=(20, 5))
        self.colorspace_var = ctk.StringVar(value="sRGB")
        ctk.CTkOptionMenu(left, values=["sRGB", "Adobe RGB", "ProPhoto RGB"], 
                         variable=self.colorspace_var).pack(padx=20, fill="x")
        
        # ====================== CENTER - PALETTE ======================
        center = ctk.CTkFrame(main, fg_color="#1A1A1A", corner_radius=16)
        center.pack(side="left", fill="both", expand=True)
        
        # Main Palette
        self.main_palette_frame = ctk.CTkFrame(center, fg_color="transparent")
        self.main_palette_frame.pack(fill="x", pady=(30, 10), padx=30)
        
        ctk.CTkLabel(self.main_palette_frame, text="MAIN PALETTE", 
                    font=ctk.CTkFont(size=16, weight="bold")).pack(anchor="w", pady=(0, 12))
        
        self.palette_swatches = []
        self.palette_labels = []
        self.create_palette_row(self.main_palette_frame, "main")
        
        # Tints Row
        ctk.CTkLabel(center, text="TINTS", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=30, pady=(25, 8))
        self.tints_frame = ctk.CTkFrame(center, fg_color="transparent")
        self.tints_frame.pack(fill="x", padx=30)
        self.create_palette_row(self.tints_frame, "tints", smaller=True)
        
        # Shades Row
        ctk.CTkLabel(center, text="SHADES", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=30, pady=(25, 8))
        self.shades_frame = ctk.CTkFrame(center, fg_color="transparent")
        self.shades_frame.pack(fill="x", padx=30)
        self.create_palette_row(self.shades_frame, "shades", smaller=True)
        
        # Tones Row
        ctk.CTkLabel(center, text="TONES", font=ctk.CTkFont(size=14, weight="bold")).pack(anchor="w", padx=30, pady=(25, 8))
        self.tones_frame = ctk.CTkFrame(center, fg_color="transparent")
        self.tones_frame.pack(fill="x", padx=30)
        self.create_palette_row(self.tones_frame, "tones", smaller=True)
        
        # ====================== RIGHT PANEL - Recent & Export ======================
        right = ctk.CTkFrame(main, width=320, corner_radius=16)
        right.pack(side="right", fill="y")
        right.pack_propagate(False)
        
        ctk.CTkLabel(right, text="Recent Palettes", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=(20, 10))
        
        self.recent_frame = ctk.CTkScrollableFrame(right, fg_color="transparent")
        self.recent_frame.pack(fill="both", expand=True, padx=15, pady=10)
        
        # Export Buttons
        ctk.CTkLabel(right, text="Export", font=ctk.CTkFont(size=18, weight="bold")).pack(pady=(30, 10))
        
        ctk.CTkButton(right, text="Copy CSS Variables", command=self.copy_css).pack(pady=6, padx=20, fill="x")
        ctk.CTkButton(right, text="Copy Tailwind Config", command=self.copy_tailwind).pack(pady=6, padx=20, fill="x")
        ctk.CTkButton(right, text="Export as .ase (ASE)", command=self.export_ase).pack(pady=6, padx=20, fill="x")
        ctk.CTkButton(right, text="Save Palette", fg_color="#8B5CF6", command=self.save_palette).pack(pady=12, padx=20, fill="x")
        
        # Bottom bar
        bottom = ctk.CTkFrame(self, height=50, fg_color="#111111")
        bottom.pack(fill="x", padx=20, pady=20)
        
        ctk.CTkButton(bottom, text="Random Palette", command=self.random_palette).pack(side="left", padx=20)
        ctk.CTkButton(bottom, text="Copy All HEX", command=self.copy_all_hex).pack(side="right", padx=20)
        
    def create_palette_row(self, parent, row_type, smaller=False):
        frame = ctk.CTkFrame(parent, fg_color="transparent")
        frame.pack(fill="x")
        
        size = 110 if not smaller else 75
        self.palette_swatches.append([])
        self.palette_labels.append([])
        
        for i in range(8):  # max 8 for now
            swatch_frame = ctk.CTkFrame(frame, width=size, height=size, fg_color="#222222", corner_radius=12)
            swatch_frame.pack(side="left", padx=6 if not smaller else 4, pady=8)
            swatch_frame.pack_propagate(False)
            
            swatch = ctk.CTkFrame(swatch_frame, width=size-20, height=size-40, fg_color="#000000", corner_radius=8)
            swatch.place(relx=0.5, rely=0.4, anchor="center")
            
            hex_label = ctk.CTkLabel(swatch_frame, text="", font=ctk.CTkFont(size=11), text_color="#AAAAAA")
            hex_label.place(relx=0.5, rely=0.85, anchor="center")
            
            self.palette_swatches[-1].append(swatch)
            self.palette_labels[-1].append(hex_label)
            
            # Click to copy
            swatch.bind("<Button-1>", lambda e, idx=i, rtype=row_type: self.copy_color(idx, rtype))
    
    def pick_base_color(self):
        color = colorchooser.askcolor(initialcolor=self.base_color)
        if color[1]:
            self.base_color = color[1]
            self.base_color_frame.configure(fg_color=self.base_color)
            self.base_hex_label.configure(text=self.base_color.upper())
            self.generate_palette()
    
    def hex_to_rgb(self, hex_color):
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    
    def rgb_to_hex(self, rgb):
        return '#{:02x}{:02x}{:02x}'.format(int(rgb[0]*255), int(rgb[1]*255), int(rgb[2]*255))
    
    def generate_palette(self, *args):
        num_colors = int(self.size_var.get())
        harmony = self.harmony_var.get()
        base_rgb = self.hex_to_rgb(self.base_color)
        base_hls = colorsys.rgb_to_hls(*[x/255 for x in base_rgb])
        
        palette = []
        
        sat_boost = self.sat_slider.get() / 100.0
        lum_base = self.lum_slider.get() / 100.0
        
        for i in range(num_colors):
            if harmony == "Monochromatic":
                hue = base_hls[0]
                lum = max(0.2, min(0.9, base_hls[1] + (i - num_colors//2) * 0.12))
            elif harmony == "Analogous":
                hue = (base_hls[0] + (i - num_colors//2) * 0.08) % 1.0
                lum = base_hls[1]
            elif harmony == "Complementary":
                hue = base_hls[0] if i % 2 == 0 else (base_hls[0] + 0.5) % 1.0
                lum = base_hls[1] * (0.7 + i * 0.08)
            elif harmony == "Triadic":
                hue = (base_hls[0] + i * 0.333) % 1.0
                lum = base_hls[1] * (0.85 + (i % 2) * 0.1)
            elif harmony == "Tetradic":
                hue = (base_hls[0] + i * 0.25) % 1.0
                lum = base_hls[1]
            else:  # default to Analogous-like
                hue = (base_hls[0] + i * 0.1) % 1.0
                lum = base_hls[1]
            
            # Apply boosts
            sat = min(1.0, base_hls[2] * sat_boost)
            lum = max(0.15, min(0.92, lum * (0.6 + lum_base * 0.8)))
            
            rgb = colorsys.hls_to_rgb(hue, lum, sat)
            palette.append(self.rgb_to_hex(rgb))
        
        self.current_palette = palette
        self.update_palette_display()
        self.add_to_recent(palette)
    
    def update_palette_display(self):
        # Main palette
        for i, swatch in enumerate(self.palette_swatches[0]):
            if i < len(self.current_palette):
                color = self.current_palette[i]
                swatch.configure(fg_color=color)
                self.palette_labels[0][i].configure(text=color.upper())
            else:
                swatch.configure(fg_color="#222222")
                self.palette_labels[0][i].configure(text="")
        
        # Tints, Shades, Tones (simplified but nice)
        self.generate_variations()
    
    def generate_variations(self):
        # Tints (lighter)
        for i, swatch in enumerate(self.palette_swatches[1]):
            if i < len(self.current_palette):
                base = self.hex_to_rgb(self.current_palette[i])
                base_hls = colorsys.rgb_to_hls(*[x/255 for x in base])
                tint = colorsys.hls_to_rgb(base_hls[0], min(0.95, base_hls[1] + 0.25), base_hls[2])
                color = self.rgb_to_hex(tint)
                swatch.configure(fg_color=color)
                self.palette_labels[1][i].configure(text=color.upper()[:7])  # short
            else:
                swatch.configure(fg_color="#222222")
        
        # Shades (darker)
        for i, swatch in enumerate(self.palette_swatches[2]):
            if i < len(self.current_palette):
                base = self.hex_to_rgb(self.current_palette[i])
                base_hls = colorsys.rgb_to_hls(*[x/255 for x in base])
                shade = colorsys.hls_to_rgb(base_hls[0], max(0.1, base_hls[1] - 0.35), base_hls[2])
                color = self.rgb_to_hex(shade)
                swatch.configure(fg_color=color)
                self.palette_labels[2][i].configure(text=color.upper()[:7])
            else:
                swatch.configure(fg_color="#222222")
        
        # Tones (desaturated)
        for i, swatch in enumerate(self.palette_swatches[3]):
            if i < len(self.current_palette):
                base = self.hex_to_rgb(self.current_palette[i])
                base_hls = colorsys.rgb_to_hls(*[x/255 for x in base])
                tone = colorsys.hls_to_rgb(base_hls[0], base_hls[1], max(0.15, base_hls[2] * 0.4))
                color = self.rgb_to_hex(tone)
                swatch.configure(fg_color=color)
                self.palette_labels[3][i].configure(text=color.upper()[:7])
            else:
                swatch.configure(fg_color="#222222")
    
    def add_to_recent(self, palette):
        self.recent_palettes.insert(0, (palette, datetime.now().strftime("%H:%M")))
        if len(self.recent_palettes) > 6:
            self.recent_palettes.pop()
        self.update_recent_display()
    
    def update_recent_display(self):
        # Clear previous
        for widget in self.recent_frame.winfo_children():
            widget.destroy()
        
        for palette_data, time in self.recent_palettes:
            frame = ctk.CTkFrame(self.recent_frame, height=70, fg_color="#222222", corner_radius=10)
            frame.pack(fill="x", pady=6, padx=8)
            
            for color in palette_data[:5]:
                sw = ctk.CTkFrame(frame, width=28, height=28, fg_color=color, corner_radius=6)
                sw.pack(side="left", padx=3, pady=8)
            
            ctk.CTkLabel(frame, text=time, font=ctk.CTkFont(size=10)).pack(side="right", padx=10)
            
            frame.bind("<Button-1>", lambda e, p=palette_data: self.load_recent(p))
    
    def load_recent(self, palette):
        self.current_palette = palette
        self.update_palette_display()
    
    def copy_color(self, index, row_type):
        try:
            if row_type == "main":
                color = self.current_palette[index]
            else:
                # For variations we approximate from current palette
                color = self.current_palette[index % len(self.current_palette)]
            pyperclip.copy(color.upper())
            messagebox.showinfo("Copied", f"Copied {color.upper()} to clipboard!")
        except:
            pass
    
    def copy_all_hex(self):
        text = "\n".join(self.current_palette)
        pyperclip.copy(text)
        messagebox.showinfo("Copied", "All HEX codes copied!")
    
    def copy_css(self):
        css = ":root {\n"
        for i, color in enumerate(self.current_palette):
            css += f"  --color-{i+1}: {color};\n"
        css += "}"
        pyperclip.copy(css)
        messagebox.showinfo("Copied", "CSS Variables copied!")
    
    def copy_tailwind(self):
        tailwind = "colors: {\n"
        for i, color in enumerate(self.current_palette):
            tailwind += f"  'palette-{i+1}': '{color}',\n"
        tailwind += "}"
        pyperclip.copy(tailwind)
        messagebox.showinfo("Copied", "Tailwind config copied!")
    
    def export_ase(self):
        # Simple placeholder - real ASE export is binary, this just saves JSON for now
        data = {"palette": self.current_palette, "name": "Aether Export"}
        with open("palette_export.json", "w") as f:
            json.dump(data, f, indent=2)
        messagebox.showinfo("Exported", "Palette saved as palette_export.json")
    
    def save_palette(self):
        name = ctk.CTkInputDialog(text="Palette name:", title="Save Palette").get_input()
        if name:
            data = {
                "name": name,
                "colors": self.current_palette,
                "timestamp": datetime.now().isoformat()
            }
            if not os.path.exists("palettes"):
                os.mkdir("palettes")
            with open(f"palettes/{name.replace(' ', '_')}.json", "w") as f:
                json.dump(data, f, indent=2)
            messagebox.showinfo("Saved", f"Palette '{name}' saved!")
    
    def random_palette(self):
        # Random beautiful base color
        h = random.random()
        s = random.uniform(0.7, 1.0)
        l = random.uniform(0.4, 0.7)
        rgb = colorsys.hls_to_rgb(h, l, s)
        self.base_color = self.rgb_to_hex(rgb)
        self.base_color_frame.configure(fg_color=self.base_color)
        self.base_hex_label.configure(text=self.base_color.upper())
        self.generate_palette()

if __name__ == "__main__":
    # pip install customtkinter pyperclip
    app = AdvancedPaletteGenerator()
    app.mainloop()