# empty
import json
import os
import tkinter as tk
from tkinter import messagebox, font, ttk
import time

# Try to load a local TTF font using Pillow (PIL)
def load_ttf_font_path(filename):
	path = os.path.join(os.path.dirname(__file__), filename)
	if os.path.isfile(path):
		return path
	return None


def load_data():
	path = os.path.join(os.path.dirname(__file__), 'atomicnumber.json')
	try:
		with open(path, 'r', encoding='utf-8') as f:
			return json.load(f)
	except Exception as e:
		messagebox.showerror('Error', f'Failed to load atomicnumber.json:\n{e}')
		return {}


CATEGORY_COLORS = {
	'alkali_metal': "#FFA2B2",            # صورتی (فلز قلیایی)
	'transition_metal': "#F8E42A",        # زرد (فلز واسطه)
	'metalloid': "#7EC42F",               # سبز (شبه فلز)
	'nonmetal': "#58CAFF",                # آبی روشن (نافلز)
	'noble_gas': "#9171CE",               # بنفش (گاز نجیب)
	'actinide_or_lanthanide': "#FDAE38",  # نارنجی (اِکتینید/لانتانید)
	'alkaline_earth_metal': "#FFD7A6"     # نارنجی روشن (فلز قلیایی خاکی)
}

CATEGORY_NAMES_PERSIAN = {
	'alkali_metal': 'فلز قلیایی',
	'transition_metal': 'فلز واسطه',
	'metalloid': 'شبه فلز',
	'nonmetal': 'نافلز',
	'noble_gas': 'گاز نجیب',
	'actinide_or_lanthanide': 'اکتینید/لانتانید',
	'alkaline_earth_metal': 'فلز قلیایی خاکی'
}


class Tooltip:
	"""Simple tooltip for tkinter widgets."""
	def __init__(self, widget, text, delay=400):
		self.widget = widget
		self.text = text
		self.delay = delay
		self.tipwindow = None
		self.id = None
		widget.bind('<Enter>', self.schedule)
		widget.bind('<Leave>', self.hide)

	def schedule(self, event=None):
		self.unschedule()
		self.id = self.widget.after(self.delay, self.show)

	def unschedule(self):
		if self.id:
			self.widget.after_cancel(self.id)
			self.id = None

	def show(self):
		if self.tipwindow:
			return
		x = self.widget.winfo_rootx() + 20
		y = self.widget.winfo_rooty() + self.widget.winfo_height() + 2
		self.tipwindow = tw = tk.Toplevel(self.widget)
		tw.wm_overrideredirect(True)
		tw.wm_geometry(f'+{x}+{y}')
		lbl = tk.Label(tw, text=self.text, bg='#333', fg='white', bd=1, relief='solid', font=("Vazirmatn", 9))
		lbl.pack()

	def hide(self, event=None):
		self.unschedule()
		if self.tipwindow:
			self.tipwindow.destroy()
			self.tipwindow = None


def shade_color(hex_color, factor=0.9):
	"""Return a darker shade of hex_color by factor."""
	hex_color = hex_color.lstrip('#')
	r = int(hex_color[0:2], 16)
	g = int(hex_color[2:4], 16)
	b = int(hex_color[4:6], 16)
	r = max(0, int(r * factor))
	g = max(0, int(g * factor))
	b = max(0, int(b * factor))
	return f"#{r:02x}{g:02x}{b:02x}"


def brighten_color(hex_color, factor=1.15):
	"""Return a brighter shade of hex_color by factor."""
	hex_color = hex_color.lstrip('#')
	r = int(hex_color[0:2], 16)
	g = int(hex_color[2:4], 16)
	b = int(hex_color[4:6], 16)
	r = min(255, int(r * factor))
	g = min(255, int(g * factor))
	b = min(255, int(b * factor))
	return f"#{r:02x}{g:02x}{b:02x}"


class ElementViewer:
	def __init__(self, root, data):
		self.root = root
		self.data = data

		root.title('نمایش عنصر با عدد اتمی')

		# Try to register Vazirmatn font
		font_path = load_ttf_font_path('Vazirmatn-Regular.ttf')
		if font_path:
			try:
				if os.name == 'nt':
					from ctypes import windll
					windll.gdi32.AddFontResourceExW(font_path, 0x10, 0)
					root.update_idletasks()
			except Exception:
				pass

		# set fonts with Vazirmatn
		default_font = font.Font(family="Vazirmatn", size=10)
		big_font = font.Font(family="Vazirmatn", size=36, weight='bold')

		# ttk style
		style = ttk.Style()
		try:
			style.theme_use('clam')
		except Exception:
			pass
		style.configure('TButton', padding=6, font=("Vazirmatn", 10))
		style.configure('Header.TLabel', background='#263238', foreground='white', font=("Vazirmatn", 14, 'bold'))
		style.configure('Legend.TLabel', font=("Vazirmatn", 9))

		# header
		self.header = tk.Frame(root, bg='#263238')
		self.header.pack(fill='x')
		self.lbl_title = tk.Label(self.header, text='نمایش عناصر — جدول دوره‌ای', bg='#263238', fg='white', font=font.Font(family='Vazirmatn', size=16, weight='bold'))
		self.lbl_title.pack(side='left', padx=12, pady=8)

		# toolbar
		self.toolbar = tk.Frame(root, bg='#ECEFF1')
		self.toolbar.pack(fill='x', padx=12, pady=8)
		# entry and main buttons
		lbl = tk.Label(self.toolbar, text='عدد اتمی:', bg='#ECEFF1', font=default_font)
		lbl.pack(side='left')
		self.entry = tk.Entry(self.toolbar, font=default_font, width=12)
		self.entry.pack(side='left', padx=8)
		self.entry.bind('<Return>', self.on_enter)
		btn = ttk.Button(self.toolbar, text='نمایش', command=self.on_enter)
		btn.pack(side='left', padx=6)
		
		radius_btn = ttk.Button(self.toolbar, text='شعاع اتمی', command=self.open_radius_compare)
		radius_btn.pack(side='left', padx=6)
		
		table_btn = ttk.Button(self.toolbar, text='جدول دوره‌ای', command=self.open_periodic_table)
		table_btn.pack(side='left', padx=6)

		# theme toggle (removed - using single light theme)

		# legend (sidebar)
		self.legend = tk.Frame(root, width=180, bg='#F5F5F5')
		self.legend.pack(side='right', fill='y', padx=(0,10), pady=10)
		self.legend_title = tk.Label(self.legend, text='راهنما (دسته‌ها)', bg='#F5F5F5', font=font.Font(family='Vazirmatn', size=11, weight='bold'))
		self.legend_title.pack(pady=(8,6))
		for key, name in CATEGORY_NAMES_PERSIAN.items():
			color = CATEGORY_COLORS.get(key, '#DDD')
			row = tk.Frame(self.legend, bg='#F5F5F5')
			row.pack(fill='x', padx=8, pady=3)
			swatch = tk.Canvas(row, width=18, height=12, bg=color, highlightthickness=0)
			swatch.pack(side='right')
			lbl = tk.Label(row, text=name, bg='#F5F5F5', anchor='w', font=("Vazirmatn", 10))
			lbl.pack(side='right', padx=6)

		# status bar
		self.status_var = tk.StringVar(value='آماده')
		status = tk.Label(root, textvariable=self.status_var, bd=1, relief='sunken', anchor='w')
		status.pack(side='bottom', fill='x')
		self.status_label = status

		# square for symbol with atomic number and mass
		self.square_frame = tk.Frame(root, width=200, height=200, bd=2, relief='ridge')
		self.square_frame.pack(padx=12, pady=(6, 2))
		self.square_frame.pack_propagate(False)

		# middle: symbol (centered)
		middle_frame = tk.Frame(self.square_frame)
		middle_frame.pack(expand=True, fill='both')
		
		self.symbol_label = tk.Label(middle_frame, text='', font=big_font)
		self.symbol_label.pack(expand=True)
		
		# bottom: atomic number (left) and mass (under symbol)
		bottom_frame = tk.Frame(self.square_frame)
		bottom_frame.pack(fill='x', padx=5, pady=(0, 5))
		
		# left side: atomic number
		left_frame = tk.Frame(bottom_frame)
		left_frame.pack(side='left')
		
		self.atomic_num_label = tk.Label(left_frame, text='', font=font.Font(family="Vazirmatn", size=10), justify='left')
		self.atomic_num_label.pack(anchor='w')
		
		# center: mass (under symbol)
		center_frame = tk.Frame(bottom_frame)
		center_frame.pack(expand=True, side='left')
		
		self.mass_label_in_square = tk.Label(center_frame, text='', font=font.Font(family="Vazirmatn", size=9), justify='center')
		self.mass_label_in_square.pack(anchor='center')

		# small info under symbol
		self.info_label = tk.Label(root, text='', justify='right', font=default_font)
		self.info_label.pack(pady=(4, 6))

		# details text box
		self.details = tk.Text(root, width=60, height=18, wrap='word', font=default_font)
		self.details.pack(padx=12, pady=6, fill='both', expand=True)
		self.details.config(state='disabled')

	def on_enter(self, event=None):
		txt = self.entry.get().strip()
		if not txt:
			return
		try:
			num = int(txt)
		except ValueError:
			messagebox.showwarning('خطا', 'لطفاً یک عدد اتمی معتبر وارد کنید.')
			return

		key = str(num)
		elem = self.data.get(key)
		if not elem:
			messagebox.showinfo('یافت نشد', f'اطلاعات عنصر با عدد اتمی {num} در فایل موجود نیست.')
			return

		# set category color
		cat = elem.get('category', '')
		# override: group 2 are alkaline earth metals
		try:
			if int(elem.get('group', 0)) == 2:
				cat = 'alkaline_earth_metal'
		except Exception:
			pass
		color = CATEGORY_COLORS.get(cat, '#FFFFFF')

		symbol = elem.get('symbol', '')
		name = elem.get('name', '')
		mass = elem.get('atomic_mass', '')

		self.square_frame.config(bg=color)
		self.atomic_num_label.config(text=str(num), bg=color)
		self.symbol_label.config(text=symbol, bg=color)
		self.mass_label_in_square.config(text=mass, bg=color)
		self.info_label.config(text=f'{name}')
		
		# set all frames background color
		for widget in self.square_frame.winfo_children():
			if isinstance(widget, tk.Frame):
				widget.config(bg=color)
				for child in widget.winfo_children():
					if isinstance(child, tk.Frame):
						child.config(bg=color)

		# compose details
		lines = []
		lines.append(f"{'='*40}")
		lines.append(f"نام: {name}")
		lines.append(f"نماد: {symbol}")
		lines.append(f"عدد اتمی: {num}")
		lines.append(f"جرم اتمی: {mass}")
		cat_persian = CATEGORY_NAMES_PERSIAN.get(cat, cat)
		lines.append(f"دسته: {cat_persian}")
		group = elem.get('group', '')
		period = elem.get('period', '')
		lines.append(f"گروه: {group} | دوره: {period}")
		lines.append(f"{'='*40}")
		if elem.get('appearance'):
			lines.append('')
			lines.append('📋 ظاهر:')
			lines.append(elem.get('appearance'))
		if elem.get('properties'):
			lines.append('')
			lines.append('🔬 خواص و ویژگی‌ها:')
			lines.append(elem.get('properties'))
		if elem.get('notable_compounds'):
			comps = elem.get('notable_compounds')
			lines.append('')
			lines.append('🧪 ترکیبات شناخته‌شده:')
			lines.append(', '.join(comps))
		if elem.get('notable_reactions'):
			rxns = elem.get('notable_reactions')
			lines.append('')
			lines.append('⚛️ واکنش‌های شیمیایی:')
			for rxn in rxns:
				lines.append('  • ' + rxn)

		self.details.config(state='normal')
		self.details.delete('1.0', 'end')
		self.details.tag_config('right', justify='right')
		self.details.insert('1.0', '\n'.join(lines), 'right')
		self.details.config(state='disabled')

	def display_element(self, num):
		"""Display element info in main panel by atomic number."""
		key = str(num)
		elem = self.data.get(key)
		if not elem:
			self.status_var.set('عنصر یافت نشد')
			return
		# set category color
		cat = elem.get('category', '')
		# override: group 2 are alkaline earth metals
		try:
			if int(elem.get('group', 0)) == 2:
				cat = 'alkaline_earth_metal'
		except Exception:
			pass
		color = CATEGORY_COLORS.get(cat, '#FFFFFF')
		self.square_frame.config(bg=color)
		self.atomic_num_label.config(text=str(num), bg=color)
		self.symbol_label.config(text=elem.get('symbol',''), bg=color)
		self.mass_label_in_square.config(text=elem.get('atomic_mass',''), bg=color)
		self.info_label.config(text=elem.get('name',''))
		for widget in self.square_frame.winfo_children():
			if isinstance(widget, tk.Frame):
				widget.config(bg=color)

		# compose details (reuse on_enter formatting)
		lines = []
		lines.append(f"{'='*40}")
		lines.append(f"نام: {elem.get('name','')}")
		lines.append(f"نماد: {elem.get('symbol','')}")
		lines.append(f"عدد اتمی: {num}")
		lines.append(f"جرم اتمی: {elem.get('atomic_mass','')}")
		cat_persian = CATEGORY_NAMES_PERSIAN.get(cat, cat)
		lines.append(f"دسته: {cat_persian}")
		group = elem.get('group', '')
		period = elem.get('period', '')
		lines.append(f"گروه: {group} | دوره: {period}")
		lines.append(f"{'='*40}")
		if elem.get('appearance'):
			lines.append('')
			lines.append('📋 ظاهر:')
			lines.append(elem.get('appearance'))
		if elem.get('properties'):
			lines.append('')
			lines.append('🔬 خواص و ویژگی‌ها:')
			lines.append(elem.get('properties'))
		if elem.get('notable_compounds'):
			comps = elem.get('notable_compounds')
			lines.append('')
			lines.append('🧪 ترکیبات شناخته‌شده:')
			lines.append(', '.join(comps))
		if elem.get('notable_reactions'):
			rxns = elem.get('notable_reactions')
			lines.append('')
			lines.append('⚛️ واکنش‌های شیمیایی:')
			for rxn in rxns:
				lines.append('  • ' + rxn)

		self.details.config(state='normal')
		self.details.delete('1.0', 'end')
		self.details.tag_config('right', justify='right')
		self.details.insert('1.0', '\n'.join(lines), 'right')
		self.details.config(state='disabled')
		# update status briefly
		self.status_var.set(f'نمایش {elem.get("name","") }')
		self.root.after(3000, lambda: self.status_var.set('آماده'))

	# dark-mode removed: using single light theme by default

	def _animate_bg(self, widget, orig_bg, target_bg, steps=6, delay=25):
		"""Animate background color from orig_bg to target_bg."""
		# simple approach: alternate once then set to target
		try:
			widget.after_cancel(getattr(widget, '_anim_id', None))
		except Exception:
			pass
		def step(i):
			if i >= steps:
				widget.config(bg=target_bg)
				return
			# interpolate by toggling between colors using shade/brighten
			if i % 2 == 0:
				col = shade_color(orig_bg, 0.85)
			else:
				col = brighten_color(orig_bg, 1.08)
			widget.config(bg=col)
			widget._anim_id = widget.after(delay, lambda: step(i+1))
		step(0)

	def animate_click(self, widget, orig_bg):
		"""Flash a brighter color briefly to simulate a click ripple."""
		try:
			bright = brighten_color(orig_bg, 1.25)
			widget.config(bg=bright)
			widget.after(120, lambda: widget.config(bg=orig_bg))
		except Exception:
			pass


	def _on_hover(self, widget, orig_bg, name):
		# animate to darker shade
		try:
			self._animate_bg(widget, orig_bg, shade_color(orig_bg, 0.75))
		except Exception:
			pass

	def _on_leave(self, widget, orig_bg):
		try:
			# animate back to original
			self._animate_bg(widget, widget.cget('bg'), orig_bg)
		except Exception:
			pass

	def open_radius_compare(self):
		"""Open a new window for comparing atomic radius"""
		compare_window = tk.Toplevel(self.root)
		compare_window.title('مقایسه شعاع اتمی')
		compare_window.geometry('400x400')
		
		# Font
		default_font = font.Font(family="Vazirmatn", size=10)
		
		# Title
		tk.Label(compare_window, text='مقایسه شعاع اتمی دو عنصر', font=font.Font(family="Vazirmatn", size=12, weight='bold')).pack(pady=10)
		
		# First element
		tk.Label(compare_window, text='عدد اتمی عنصر اول:', font=default_font).pack(pady=5)
		entry1 = tk.Entry(compare_window, font=default_font, width=20)
		entry1.pack(pady=5)
		
		# Second element
		tk.Label(compare_window, text='عدد اتمی عنصر دوم:', font=default_font).pack(pady=5)
		entry2 = tk.Entry(compare_window, font=default_font, width=20)
		entry2.pack(pady=5)
		
		# Result label
		result_label = tk.Label(compare_window, text='', font=default_font, justify='center', wraplength=350)
		result_label.pack(pady=15)
		
		def compare():
			try:
				num1 = int(entry1.get().strip())
				num2 = int(entry2.get().strip())
				
				if str(num1) not in self.data or str(num2) not in self.data:
					result_label.config(text='یکی از عناصر موجود نیست!', fg='red')
					return
				
				elem1 = self.data[str(num1)]
				elem2 = self.data[str(num2)]
				
				radius1 = elem1.get('atomic_radius')
				radius2 = elem2.get('atomic_radius')
				
				if not radius1 or not radius2:
					result_label.config(text='اطلاعات شعاع موجود نیست!', fg='red')
					return
				
				r1 = float(radius1)
				r2 = float(radius2)
				name1 = elem1.get('name', '')
				name2 = elem2.get('name', '')
				
				if r1 > r2:
					text = f'{name1} شعاع بزرگ‌تری دارد\nنسبت به {name2}'
					result_label.config(text=text, fg='green')
				elif r2 > r1:
					text = f'{name2} شعاع بزرگ‌تری دارد\nنسبت به {name1}'
					result_label.config(text=text, fg='blue')
				else:
					text = f'شعاع {name1} و {name2} برابر است'
					result_label.config(text=text, fg='purple')
			except ValueError:
				result_label.config(text='لطفاً اعداد معتبر وارد کنید!', fg='red')
		
		# Compare button
		compare_btn = tk.Button(compare_window, text='مقایسه', command=compare, font=default_font, bg='#81D4FA', padx=30, pady=15, width=12, height=2)
		compare_btn.pack(pady=10)

	def open_periodic_table(self):
		"""Open a new window with interactive periodic table"""
		table_window = tk.Toplevel(self.root)
		table_window.title('جدول دوره‌ای')
		table_window.geometry('1400x800')
		
		# Font
		small_font = font.Font(family="Vazirmatn", size=7)
		
		# Title
		tk.Label(table_window, text='جدول دوره‌ای عناصر', font=font.Font(family="Vazirmatn", size=14, weight='bold')).pack(pady=10)

		# Controls: filters (single light theme)
		ctrl_bg = '#ECEFF1'
		win_fg = 'black'
		controls = tk.Frame(table_window, bg=ctrl_bg)
		controls.pack(fill='x', padx=12)
		filter_label = tk.Label(controls, text='فیلتر دسته‌ها:', font=font.Font(family="Vazirmatn", size=10))
		filter_label.pack(side='right', padx=(0,8))
		category_vars = {}
		for key, name in CATEGORY_NAMES_PERSIAN.items():
			var = tk.BooleanVar(value=True)
			cb = tk.Checkbutton(controls, text=name, variable=var, anchor='w', bg=ctrl_bg, fg=win_fg, font=("Vazirmatn", 9), relief='flat')
			cb.pack(side='right', padx=6)
			category_vars[key] = var

		# Frame for grid
		frame = tk.Frame(table_window)
		frame.pack(fill='both', expand=True, padx=10, pady=10)
		
		# Create periodic table grid
		def show_element(num):
			# update main panel instead of messagebox
			self.display_element(num)
		
		# Dictionary to store button positions
		positions = {}
		
		# Fill positions for all elements
		for num in range(1, 119):
			elem = self.data.get(str(num))
			if not elem:
				continue
			
			group = elem.get('group', 0)
			period = elem.get('period', 0)
			
			# Special positioning for lanthanides and actinides
			if 57 <= num <= 71:  # Lanthanides
				positions[num] = (num - 57 + 3, 8)
			elif 89 <= num <= 103:  # Actinides
				positions[num] = (num - 89 + 3, 9)
			else:
				positions[num] = (group, period)
		
		# Helper mapping to update visibility
		btns_by_category = {}
		self.table_buttons = {}
		def update_visibility():
			for n, info in self.table_buttons.items():
				cat = info['category']
				btn = info['button']
				if category_vars.get(cat, tk.BooleanVar()).get():
					btn.grid()
				else:
					btn.grid_remove()

		# Create all buttons
		for num in range(1, 119):
			elem = self.data.get(str(num))
			if not elem or num not in positions:
				continue
			
			col, row = positions[num]
			
			# Get color by category
			cat = elem.get('category', '')
			# override: group 2 are alkaline earth metals
			try:
				if int(elem.get('group', 0)) == 2:
					cat = 'alkaline_earth_metal'
			except Exception:
				pass
			bg_color = CATEGORY_COLORS.get(cat, '#FFFFFF')
			
			# Create button for each element
			btn = tk.Button(
				frame,
				text=f"{elem.get('symbol', '')}\n{num}",
				font=small_font,
				width=5,
				height=2,
				bg=bg_color,
				relief='raised',
				bd=1,
				command=None
			)
			# hover effect and tooltip
			orig_bg = bg_color
			btn.bind('<Enter>', lambda e, b=btn, c=orig_bg, n=elem.get('name',''): self._on_hover(b, c, n))
			btn.bind('<Leave>', lambda e, b=btn, c=orig_bg: self._on_leave(b, c))
			# set foreground according to theme
			try:
				btn.config(fg=win_fg)
			except Exception:
				pass
			Tooltip(btn, f"{elem.get('name','')} ({elem.get('symbol','')})")
			btn.grid(row=row, column=col, padx=2, pady=2, sticky='nsew')
			# store for filter updates
			self.table_buttons[num] = {'button': btn, 'category': elem.get('category','')}
			# now set command capturing the actual btn
			try:
				btn.config(command=lambda n=num, b=btn, b_bg=bg_color: (show_element(n), self.animate_click(b, b_bg)))
			except Exception:
				pass

			# no persistent window-tracking (dark mode removed)
		
		# Configure grid weights for resizing
		for i in range(20):
			frame.grid_rowconfigure(i, weight=1)
			frame.grid_columnconfigure(i, weight=1)

		# bind checkbox variables to visibility updater
		for v in category_vars.values():
			v.trace_add('write', lambda *a: update_visibility())


def main():
	data = load_data()
	root = tk.Tk()
	app = ElementViewer(root, data)
	root.mainloop()


if __name__ == '__main__':
	main()

