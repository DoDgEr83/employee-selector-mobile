import os
import csv
import datetime

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.checkbox import CheckBox
from kivy.uix.button import Button
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.popup import Popup
from kivy.metrics import dp
from kivy.graphics import Color, Rectangle
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.textinput import TextInput
from kivy.utils import platform


if platform == 'android':
    from android.storage import app_storage_path
    APP_DIR = app_storage_path()
    DOWNLOAD_DIR = "/storage/emulated/0/Download"
else:
    APP_DIR = os.path.abspath("./app_data")
    DOWNLOAD_DIR = os.path.abspath("./Download")

os.makedirs(APP_DIR, exist_ok=True)
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

employees_data_file = os.path.join(APP_DIR, "Employee_Data.csv")


def _read_rows_with_fallback(path):

    try:
        with open(path, newline='', encoding='utf-8-sig') as f:
            return list(csv.reader(f))
    except UnicodeDecodeError:
        pass

    try:
        with open(path, newline='', encoding='cp1251') as f:
            return list(csv.reader(f))
    except UnicodeDecodeError:
        pass
    с
    with open(path, newline='', encoding='latin-1', errors='replace') as f:
        return list(csv.reader(f))

def try_import_from_download():

    if os.path.exists(employees_data_file):
        return
    src = os.path.join(DOWNLOAD_DIR, "Employee_Data.csv")
    if not os.path.exists(src):

        with open(employees_data_file, "w", encoding="utf-8", newline=""):
            pass
        return
    try:
        rows = _read_rows_with_fallback(src)
        with open(employees_data_file, "w", encoding="utf-8", newline="") as dst:
            w = csv.writer(dst)
            for r in rows:
                if r and len(r) >= 2 and r[0].strip():
                    w.writerow([r[0].strip(), r[1].strip()])
        print("Imported Employee_Data.csv from Download -> app storage")
    except Exception as e:
        print("Import from Download failed:", e)
        with open(employees_data_file, "w", encoding="utf-8", newline=""):
            pass

def load_employees():

    emps = []
    if os.path.exists(employees_data_file):
        try:
            rows = _read_rows_with_fallback(employees_data_file)
            for row in rows:
                if row and len(row) >= 2:
                    name = (row[0] or '').strip()
                    reg = (row[1] or '').strip()
                    if name:
                        emps.append({'name': name, 'car_reg': reg})
        except Exception as e:
            print("Error reading CSV:", e)
            emps = []
    else:
        with open(employees_data_file, "w", encoding="utf-8", newline=""):
            pass
    return sorted(emps, key=lambda x: x['name'].lower())

def save_employees(employees_list):

    with open(employees_data_file, "w", encoding="utf-8", newline='') as file_csv:
        writer = csv.writer(file_csv)
        for emp in sorted(employees_list, key=lambda x: x['name'].lower()):
            writer.writerow([emp["name"].strip(), emp["car_reg"].strip()])

def now_stamp():
    dt = datetime.datetime.now()
    return dt, dt.strftime("%d_%m_%Y_%H_%M_%p")

def popup_msg(title, message):
    layout = BoxLayout(orientation='vertical', padding=dp(16), spacing=dp(8))
    layout.add_widget(Label(text=message))
    ok = Button(text="ОК", size_hint_y=None, height=dp(44))
    layout.add_widget(ok)
    pop = Popup(title=title, content=layout, size_hint=(0.85, None), height=dp(200), auto_dismiss=False)
    ok.bind(on_press=pop.dismiss)
    pop.open()


class MainMenu(BoxLayout):
    def __init__(self, screen_manager, **kwargs):
        super().__init__(orientation='vertical', padding=dp(20), spacing=dp(20), **kwargs)
        self.screen_manager = screen_manager

        title = Label(text="✨ Employee Tool", font_size='22sp', size_hint_y=None, height=dp(48))
        self.add_widget(title)

        btn_create = Button(text="Създаване на CSV / TXT", font_size='20sp', size_hint_y=None, height=dp(56))
        btn_create.bind(on_press=lambda *_: setattr(self.screen_manager, "current", "selector"))
        self.add_widget(btn_create)

        btn_add = Button(text="Въвеждане на име и номер", font_size='20sp', size_hint_y=None, height=dp(56))
        btn_add.bind(on_press=lambda *_: setattr(self.screen_manager, "current", "add_employee"))
        self.add_widget(btn_add)

        btn_edit = Button(text="Редакция на списък", font_size='20sp', size_hint_y=None, height=dp(56))
        btn_edit.bind(on_press=lambda *_: setattr(self.screen_manager, "current", "edit_list"))
        self.add_widget(btn_edit)

        btn_exit = Button(text="Изход", font_size='20sp', size_hint_y=None, height=dp(56))
        btn_exit.bind(on_press=lambda *_: App.get_running_app().stop())
        self.add_widget(btn_exit)

class AddEmployeeForm(BoxLayout):
    def __init__(self, screen_manager, **kwargs):
        super().__init__(orientation='vertical', padding=dp(14), spacing=dp(10), **kwargs)
        self.screen_manager = screen_manager

        self.name_input = TextInput(hint_text="Име на служител")
        self.reg_input = TextInput(hint_text="Регистрационен номер")

        save_btn = Button(text="Запази", size_hint_y=None, height=dp(50))
        save_btn.bind(on_press=self.save_employee)

        back_btn = Button(text="Назад", size_hint_y=None, height=dp(50))
        back_btn.bind(on_press=lambda *_: setattr(self.screen_manager, "current", "main"))

        self.add_widget(self.name_input)
        self.add_widget(self.reg_input)
        self.add_widget(save_btn)
        self.add_widget(back_btn)

    def save_employee(self, *_):
        name = self.name_input.text.strip()
        reg = self.reg_input.text.strip()
        if not name or not reg:
            popup_msg("Грешка", "Моля, въведи име и регистрационен номер.")
            return
        try:
            with open(employees_data_file, "a", encoding="utf-8", newline='') as file_csv:
                writer = csv.writer(file_csv, delimiter=',')
                writer.writerow([name, reg])

            self.name_input.text = ""
            self.reg_input.text = ""
            popup_msg("Успех", f"Добавен е: {name}")
        except Exception as e:
            popup_msg("Грешка", f"Неуспешен запис във вътрешната папка:\n{e}")

class EmployeeRow(BoxLayout):

    def __init__(self, name, reg, idx, checkbox_ref, **kwargs):
        super().__init__(orientation='horizontal', size_hint_y=None, height=dp(84), padding=dp(10), spacing=dp(10), **kwargs)

        bg = (0, 0, 0, 1) if idx % 2 == 0 else (1, 1, 0.6, 1)
        fg = (1, 1, 1, 1) if idx % 2 == 0 else (0, 0, 0, 1)
        with self.canvas.before:
            Color(*bg)
            self.rect = Rectangle(pos=self.pos, size=self.size)
            self.bind(pos=self._upd, size=self._upd)

        info = BoxLayout(orientation='vertical', spacing=dp(4), size_hint_x=0.85)
        l1 = Label(text=name, font_size='18sp', halign='left', valign='middle', color=fg)
        l1.bind(size=lambda i,_: setattr(i, "text_size", i.size))
        l2 = Label(text=f"Рег. №: {reg}", font_size='14sp', halign='left', valign='middle', color=fg)
        l2.bind(size=lambda i,_: setattr(i, "text_size", i.size))
        info.add_widget(l1); info.add_widget(l2)
        self.add_widget(info)

        cb = CheckBox(size_hint=(None, None), size=(dp(36), dp(36)))
        checkbox_ref[name] = cb
        holder = BoxLayout(size_hint=(None, 1), width=dp(50), padding=(0, dp(10)))
        holder.add_widget(cb)
        self.add_widget(holder)

    def _upd(self, *_):
        self.rect.pos = self.pos
        self.rect.size = self.size

class EmployeeSelector(BoxLayout):

    def __init__(self, screen_manager, **kwargs):
        super().__init__(orientation='vertical', padding=dp(10), spacing=dp(8), **kwargs)
        self.screen_manager = screen_manager
        self.selected = {}

        self.add_widget(Label(size_hint_y=None, height=dp(6)))
        title = Label(text="Employee Selector", size_hint_y=None, height=dp(46), font_size='20sp', color=(1,1,1,1))
        title.bind(size=lambda i,_: setattr(i, "text_size", i.size))
        self.add_widget(title)

        self.scroll = ScrollView()
        self.list_layout = GridLayout(cols=1, spacing=dp(4), size_hint_y=None, padding=dp(5))
        self.list_layout.bind(minimum_height=self.list_layout.setter('height'))
        self.scroll.add_widget(self.list_layout)
        self.add_widget(self.scroll)


        btn_export_all = Button(text="Генерирай CSV и TXT", size_hint_y=None, height=dp(60), font_size='20sp')
        btn_export_all.bind(on_press=self.generate_csv_and_txt)
        self.add_widget(btn_export_all)

        btn_export_regs = Button(text="Експорт само номера", size_hint_y=None, height=dp(54), font_size='18sp')
        btn_export_regs.bind(on_press=self.generate_only_regs)
        self.add_widget(btn_export_regs)

        btn_refresh = Button(text="Обнови списъка", size_hint_y=None, height=dp(50))
        btn_refresh.bind(on_press=lambda *_: self.build_employee_list())
        self.add_widget(btn_refresh)

        btn_back = Button(text="Назад", size_hint_y=None, height=dp(54))
        btn_back.bind(on_press=lambda *_: setattr(self.screen_manager, "current", "main"))
        self.add_widget(btn_back)

        self.build_employee_list()

    def build_employee_list(self):
        self.list_layout.clear_widgets()
        self.selected.clear()
        self._employees = load_employees()
        for idx, emp in enumerate(self._employees):
            row = EmployeeRow(emp["name"], emp["car_reg"], idx, self.selected)
            self.list_layout.add_widget(row)

    def _popup(self, title, message):
        popup_msg(title, message)

    def generate_csv_and_txt(self, *_):
        dt, stamp = now_stamp()
        base = os.path.join(DOWNLOAD_DIR, f"IMS_{stamp}")
        try:

            with open(base + ".csv", "w", newline='', encoding="utf-8") as f:
                w = csv.writer(f)
                w.writerow(["Дата и час на експорта: " + dt.strftime("%d.%m.%Y %H:%M")])
                w.writerow([]); w.writerow(["Име", "Рег. Номер"]); w.writerow([])
                for emp in self._employees:
                    cb = self.selected.get(emp["name"])
                    if cb and cb.active:
                        w.writerow([emp["name"], emp["car_reg"]])
            with open(base + ".txt", "w", encoding="utf-8") as f:
                f.write(f"Дата и час на експорта: {dt.strftime('%d.%m.%Y %H:%M')}\n\n")
                f.write(f"{'Име':<25}\tРег. Номер\n")
                f.write("-" * 40 + "\n")
                for emp in self._employees:
                    cb = self.selected.get(emp["name"])
                    if cb and cb.active:
                        f.write(f"{emp['name']:<25}\t{emp['car_reg']}\n")
            self._popup("Успех", "Файловете са записани в Download.")
        except Exception as e:

            base_fb = os.path.join(APP_DIR, f"IMS_{stamp}")
            try:
                with open(base_fb + ".csv", "w", newline='', encoding="utf-8") as f:
                    w = csv.writer(f)
                    w.writerow(["Дата и час на експорта: " + dt.strftime("%d.%m.%Y %H:%M")])
                    w.writerow([]); w.writerow(["Име", "Рег. Номер"]); w.writerow([])
                    for emp in self._employees:
                        cb = self.selected.get(emp["name"])
                        if cb and cb.active:
                            w.writerow([emp["name"], emp["car_reg"]])
                with open(base_fb + ".txt", "w", encoding="utf-8") as f:
                    f.write(f"Дата и час на експорта: {dt.strftime('%d.%m.%Y %H:%М')}\n\n")
                    f.write(f"{'Име':<25}\tРег. Номер\n")
                    f.write("-" * 40 + "\n")
                    for emp in self._employees:
                        cb = self.selected.get(emp["name"])
                        if cb and cb.active:
                            f.write(f"{emp['name']:<25}\t{emp['car_reg']}\n")
                self._popup("Запис вътре в приложението",
                            f"Android блокира Download.\nЗаписах тук:\n{base_fb}.csv / .txt")
            except Exception as e2:
                self._popup("Грешка", f"Download отказа: {e}\nFallback грешка: {e2}")

    def generate_only_regs(self, *_):
        dt, stamp = now_stamp()
        base = os.path.join(DOWNLOAD_DIR, f"OnlyRegs_{stamp}")
        try:
            with open(base + ".txt", "w", encoding="utf-8") as f:
                f.write("Регистрационни номера на избраните:\n\n")
                for emp in self._employees:
                    cb = self.selected.get(emp["name"])
                    if cb and cb.active:
                        f.write(emp['car_reg'] + "\n")
            self._popup("Успех", "TXT с номера е записан в Download.")
        except Exception as e:
            base_fb = os.path.join(APP_DIR, f"OnlyRegs_{stamp}")
            try:
                with open(base_fb + ".txt", "w", encoding="utf-8") as f:
                    f.write("Регистрационни номера на избраните:\n\n")
                    for emp in self._employees:
                        cb = self.selected.get(emp["name"])
                        if cb and cb.active:
                            f.write(emp['car_reg'] + "\n")
                self._popup("Запис вътре в приложението",
                            f"Android блокира Download.\nЗаписах тук:\n{base_fb}.txt")
            except Exception as e2:
                self._popup("Грешка", f"Download отказа: {e}\nFallback грешка: {e2}")


class EmployeeSelectorScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.selector_widget = None

    def on_pre_enter(self, *args):
        if self.selector_widget:
            self.selector_widget.build_employee_list()
        return super().on_pre_enter(*args)


class EmployeeEditRow(BoxLayout):

    def __init__(self, name, reg, idx, edit_callback, delete_callback, **kwargs):
        super().__init__(orientation='horizontal', size_hint_y=None, height=dp(88), padding=dp(10), spacing=dp(10), **kwargs)
        self.name_val = name
        self.reg_val = reg
        self.edit_callback = edit_callback
        self.delete_callback = delete_callback

        bg = (0, 0, 0, 1) if idx % 2 == 0 else (1, 1, 0.6, 1)
        fg = (1, 1, 1, 1) if idx % 2 == 0 else (0, 0, 0, 1)
        with self.canvas.before:
            Color(*bg)
            self.rect = Rectangle(pos=self.pos, size=self.size)
            self.bind(pos=self._upd, size=self._upd)

        info = BoxLayout(orientation='vertical', spacing=dp(4))
        l1 = Label(text=name, font_size='18sp', halign='left', valign='middle', color=fg)
        l1.bind(size=lambda i,_: setattr(i, "text_size", i.size))
        l2 = Label(text=f"Рег. №: {reg}", font_size='14sp', halign='left', valign='middle', color=fg)
        l2.bind(size=lambda i,_: setattr(i, "text_size", i.size))
        info.add_widget(l1); info.add_widget(l2)
        self.add_widget(info)

        btn_edit = Button(text="Редактирай", size_hint=(None, None), size=(dp(120), dp(50)))
        btn_edit.bind(on_press=lambda *_: self.edit_callback(self.name_val, self.reg_val))
        self.add_widget(btn_edit)

        btn_del = Button(text="🗑", size_hint=(None, None), size=(dp(50), dp(50)))
        btn_del.bind(on_press=lambda *_: self._confirm_delete())
        self.add_widget(btn_del)

    def _upd(self, *_):
        self.rect.pos = self.pos
        self.rect.size = self.size

    def _confirm_delete(self):
        layout = BoxLayout(orientation='vertical', padding=dp(16), spacing=dp(8))
        layout.add_widget(Label(text=f"Да изтрия:\n{self.name_val}?"))

        row = BoxLayout(spacing=dp(8), size_hint_y=None, height=dp(48))
        yes = Button(text="Да"); no = Button(text="Не")
        row.add_widget(yes); row.add_widget(no); layout.add_widget(row)

        popup = Popup(title="Потвърждение", content=layout, size_hint=(0.85, None), height=dp(200))
        yes.bind(on_press=lambda *_: (popup.dismiss(), self.delete_callback(self.name_val)))
        no.bind(on_press=popup.dismiss)
        popup.open()

class EditList(BoxLayout):

    def __init__(self, screen_manager, **kwargs):
        super().__init__(orientation='vertical', padding=dp(10), spacing=dp(8), **kwargs)
        self.screen_manager = screen_manager

        title = Label(text="Редакция на списъка", size_hint_y=None, height=dp(46), font_size='20sp')
        self.add_widget(title)

        self.scroll = ScrollView()
        self.container = GridLayout(cols=1, spacing=dp(4), size_hint_y=None, padding=dp(5))
        self.container.bind(minimum_height=self.container.setter('height'))
        self.scroll.add_widget(self.container)
        self.add_widget(self.scroll)

        back_btn = Button(text="Назад", size_hint_y=None, height=dp(54))
        back_btn.bind(on_press=lambda *_: setattr(self.screen_manager, "current", "main"))
        self.add_widget(back_btn)

        self.build_list()

    def build_list(self):
        self.container.clear_widgets()
        self.emps = load_employees()
        for idx, emp in enumerate(self.emps):
            row = EmployeeEditRow(emp["name"], emp["car_reg"], idx, self.edit_employee, self.delete_employee)
            self.container.add_widget(row)

    def edit_employee(self, old_name, old_reg):

        layout = BoxLayout(orientation='vertical', padding=dp(16), spacing=dp(8))
        name_in = TextInput(text=old_name, hint_text="Име")
        reg_in  = TextInput(text=old_reg,  hint_text="Рег. номер")
        layout.add_widget(name_in); layout.add_widget(reg_in)

        row = BoxLayout(spacing=dp(8), size_hint_y=None, height=dp(48))
        save = Button(text="Запази"); cancel = Button(text="Отказ")
        row.add_widget(save); row.add_widget(cancel); layout.add_widget(row)

        popup = Popup(title="Редакция", content=layout, size_hint=(0.9, None), height=dp(300))
        cancel.bind(on_press=popup.dismiss)

        def do_save(*_):
            new_name = name_in.text.strip()
            new_reg  = reg_in.text.strip()
            if not new_name or not new_reg:
                return
            for e in self.emps:
                if e["name"] == old_name and e["car_reg"] == old_reg:
                    e["name"] = new_name
                    e["car_reg"] = new_reg
                    break
            save_employees(self.emps)
            popup.dismiss()
            self.build_list()

        save.bind(on_press=do_save)
        popup.open()

    def delete_employee(self, name_to_delete):
        self.emps = [e for e in self.emps if e["name"] != name_to_delete]
        save_employees(self.emps)
        self.build_list()

class EditListScreen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.editor_widget = None

    def on_pre_enter(self, *args):
        if self.editor_widget:
            self.editor_widget.build_list()
        return super().on_pre_enter(*args)


class MainMenuScreen(Screen): pass

class EmployeeApp(App):
    def build(self):

        try_import_from_download()

        sm = ScreenManager()

        main_screen = MainMenuScreen(name="main")
        selector_screen = EmployeeSelectorScreen(name="selector")
        add_employee_screen = Screen(name="add_employee")
        edit_list_screen = EditListScreen(name="edit_list")


        main_screen.add_widget(MainMenu(screen_manager=sm))


        selector_widget = EmployeeSelector(screen_manager=sm)
        selector_screen.selector_widget = selector_widget
        selector_screen.add_widget(selector_widget)


        add_employee_screen.add_widget(AddEmployeeForm(screen_manager=sm))


        editor_widget = EditList(screen_manager=sm)
        edit_list_screen.editor_widget = editor_widget
        edit_list_screen.add_widget(editor_widget)

        sm.add_widget(main_screen)
        sm.add_widget(selector_screen)
        sm.add_widget(add_employee_screen)
        sm.add_widget(edit_list_screen)
        return sm

if __name__ == '__main__':
    EmployeeApp().run()
