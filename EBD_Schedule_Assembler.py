import requests
from bs4 import BeautifulSoup
from datetime import datetime, date, timedelta
from calendar import monthrange
import csv, os
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk

class CSV:

    def __init__(self, sunday_dates, lessons, save_path = '', professors = []):
        self.__sunday_dates = [item for item in sunday_dates]
        self.__lessons = lessons
        self.__title_row = ['Lição', 'Professor', 'Data']
        self.__save_path = save_path
        self.__professors = professors
    
    @property
    def save_path(self):
        return self.__save_path
    
    @save_path.setter
    def save_path(self, save_path):
        self.__save_path = save_path

    @property
    def professors(self):
        return self.__professors

    @professors.setter
    def professors(self, professors):
        self.__professors = professors

    def return_lessons_data(item_lesson):
        lesson = item_lesson.find("strong").text.replace(':', '')

        item_lesson.find("strong").decompose()
        lesson_name = item_lesson.text.strip().replace('    ', '')

        return lesson, lesson_name

    def return_lessons_inline_data(tuple_content):
        lesson_number = str(tuple_content[0])
        lesson_name = str(tuple_content[1])

        return f"{lesson_number} - {lesson_name}"

    def __return_row(self, lesson):
        lesson_number = lesson.find("strong").text.replace(':', '')

        lesson.find("strong").decompose()
        lesson_name = lesson.text.strip().replace('    ', '')

        return f"{lesson_number} - {lesson_name}"

    def __get_professor(self, professors_index):
        return self.__professors[professors_index]

    def __get_lesson_date(self, index_lesson):
        return format(self.__sunday_dates[index_lesson], "%d/%m/%Y")

    def __assemble_data(self):
        professors_index = -1
        for index, lesson in enumerate(self.__lessons):
            lesson_title = self.__return_row(lesson)
            
            if professors_index == len(self.__professors)-1:
                professors_index = 0
            else:
                professors_index += 1

            professor = self.__get_professor(professors_index)
            date_lesson = self.__get_lesson_date(index)

            yield lesson_title, professor, date_lesson
        
    def save_data(self):
        filename = f"Lição_Jovens_2025_{len(os.listdir(self.__save_path)) + 1}.csv"
        path_with_file = os.path.join(self.save_path+'\\',filename)

        rows = self.__assemble_data()
        with open(path_with_file, "w", newline='', encoding='utf-8') as file:
            write = csv.writer(file)

            write.writerow(self.__title_row)
            write.writerows(rows)

class WEB:

    __HEADERS = {
                    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.12; rv:55.0) Gecko/20100101 Firefox/55.0',
                }

    def __init__(self, website):
        self.__url = website

    @property
    def url(self):
        return self.__url
    
    @url.setter
    def url(self, link):
        self.__url = link

    def __scrap_website(self, url):
        request = requests.get(url, headers=self.__HEADERS)
        page = BeautifulSoup(request.content, 'html.parser')
        return page

    def __format_data(self, page_content):
        tag_search = 'p'
        class_name_search = 'comrecuo'             
        return page_content.find_all(tag_search, class_=class_name_search)   

    def return_lessons(self):
        page_content = self.__scrap_website(self.__url)
        return self.__format_data(page_content)

class Data:

    def __init__(self):
        self.__current_month = datetime.today().month
        self.__current_year  = datetime.today().year
        pass

    def __get_first_month_quarter(self, current_quarter):
        return (current_quarter - 1) * 3 + 1

    def __get_last_month_quarter(self, current_quarter):
        return (current_quarter - 1) * 3 + 3

    def __get_current_quarter(self):
        return ((self.__current_month-1) // 3) + 1
    
    def __get_first_and_last_day_quarter(self):
        current_quarter = self.__get_current_quarter()
        first_month_quarter = self.__get_first_month_quarter(current_quarter)
        last_month_quarter = self.__get_last_month_quarter(current_quarter)
        last_day_month = monthrange(self.__current_year, last_month_quarter)[1]

        first_day_quarter = date(self.__current_year, first_month_quarter, 1)
        last_day_quarter = date(self.__current_year, last_month_quarter, last_day_month)

        return first_day_quarter, last_day_quarter

    def __get_range_dates_quarter(self):
        first_day_quarter, last_day_quarter = self.__get_first_and_last_day_quarter()
        days_between_dates = (last_day_quarter - first_day_quarter).days

        for day_index in range(days_between_dates):
            yield first_day_quarter + timedelta(day_index)

    def get_all_sundays_in_quarter(self):
        dates_in_quater = self.__get_range_dates_quarter()

        for current_date in dates_in_quater:
            if current_date.isoweekday() == 7:
                yield current_date

class EBD_Schedule_Assemble:

    def __init__(self, professors, save_path, website):
        self.__professors = professors
        self.__save_path = save_path
        self.__website = website

    def assemble_EBD_schedule(self):
        web = WEB(self.__website)
        lessons = web.return_lessons()

        date = Data()        
        sunday_dates = date.get_all_sundays_in_quarter()

        cCSV = CSV(sunday_dates, lessons, self.__save_path, self.__professors)
        cCSV.save_data()

class EBD_Assembler_interface:

    def __init__(self):
        self.__professors_list = []
        self.__save_path = ''
        self.__img_add = None
        self.__img_delete = None
        self.__img_dir = None
        self.__website = ''
        self.__create_main_screen()

    def __create_main_screen(self):
        root = tk.Tk()
        root.title("Gerador de escalas")
        root.geometry("400x150")
        root.configure(bg="#2e2e2e")  # Cor de fundo escura
        root.minsize(width=400, height=300)
        root.resizable(width=False, height=True)

        self.__style_screen()
        self.__path_picker(root)
        self.__website_picker(root)
        self.__professors_list_creation(root)
        self.__action_button(root)

        root.mainloop()

    def __style_screen(self):
        style = ttk.Style()
        style.theme_use("alt")

        style.configure("TLabel", background="#2e2e2e", foreground="#ffffff", font=("Arial", 10))
        style.configure("TEntry", fieldbackground="#3e3e3e", foreground="#ffffff", insertcolor="white")
        style.configure("TButton", background="#505050", foreground="#ffffff", font=("Arial", 10))
        style.configure('TFrame', background='#2e2e2e')

        style.configure('GrowButton.TButton', padding=(0,3))
        style.configure('border.TFrame', borderwidth=2, relief='ridge')

    def __website_picker(self, root):
        container = ttk.Frame(root, width=80)
        container.grid(row=1, padx=20, pady=5, sticky='w')

        website_label = ttk.Label(container, text="Website to scrap:")
        website_label.pack(pady=0, padx=10, anchor='w')

        website_picker = ttk.Entry(container, width=50)
        website_picker.pack(pady=0, padx=10, ipady=5, side='left')

        def save_website_on_var(event):
            if (not self.__website) or (self.__website != website_picker.get().strip()):
                self.__website = website_picker.get().strip()

        website_picker.bind('<FocusOut>', save_website_on_var)



    def __fill_entry_path(self, entry_path):
        chosen_path = filedialog.askdirectory(title='Which directory do you want to save the csv?')
        entry_path.delete(0, tk.END)
        entry_path.insert(0, chosen_path)
        self.__save_path = chosen_path

    def __path_picker(self, root):
        container = ttk.Frame(root, width=80)
        container.grid(row=2, padx=20, pady=10)

        path_label = ttk.Label(container, text="Path to save CSV:")
        path_label.pack(pady=0, padx=10, anchor='w')    

        path_picker = ttk.Entry(container, width=50)
        path_picker.pack(pady=0, padx=10, ipady=5, side='left')

        fill_entry_path = lambda: self.__fill_entry_path(path_picker)

        # Atribuição de imagem: "https://www.flaticon.com/br/icones-gratis/diretorio" 
        # Diretório ícones criados por IYIKON - Flaticon
        image = Image.open("diretorio-de-arquivos.png").resize((25,20))
        self.__img_dir = ImageTk.PhotoImage(image)

        button = ttk.Button(container, width=4, image=self.__img_dir, style='GrowButton.TButton', command=fill_entry_path)
        button.pack(padx=0, side='left') 

    def __add_professor(self, professor, label_professor):
       if not professor:
           messagebox.showwarning("Warning", "You must write a professor's name!")
           return

       self.__professors_list.append(professor) 
       self.__update_professors_list(label_professor)

    def __delete_professor(self, professor, label_professor):
       try:     
            self.__professors_list.remove(professor)
       except:           
           messagebox.showerror("Erro", f"This professor's name was not found in the list!") 
           return
           
       self.__update_professors_list(label_professor)

    def __update_professors_list(self, label_professors):
        prefix_symbol = '- '
        professor_list_updated = [prefix_symbol + professor for professor in self.__professors_list]
        label_professors.config(text=f'Professors:\n{'\n'.join(professor_list_updated)}')

    def __professors_list_creation(self, root):
        container = ttk.Frame(root)
        container.grid(row=3, padx=20, pady=5, sticky='w')

        professor_label = ttk.Label(container, text="Professor name:")
        professor_label.pack(pady=0, padx=10, anchor='w')

        professor_name_entry = ttk.Entry(container, width=30)
        professor_name_entry.pack(pady=0, padx=10, ipady=2, side='left')

        add_professor_function = lambda: self.__add_professor(professor_name_entry.get().strip(), professor_name)

        # Atribuição de imagem: "https://www.flaticon.com/br/icones-gratis/adicionar" 
        # Adicionar ícones criados por Karacis - Flaticon
        image = Image.open("adicionar-botao.png").resize((20,20))
        self.__img_add = ImageTk.PhotoImage(image)

        add_professor = ttk.Button(container, width=2, image=self.__img_add, command=add_professor_function)
        add_professor.pack(padx=0, side='left') 

        delete_professor_function = lambda: self.__delete_professor(professor_name_entry.get().strip(), professor_name)

        # Atribuição de imagem: "https://www.flaticon.com/br/icones-gratis/excluir" 
        # Excluir ícones criados por Stasy - Flaticon
        image = Image.open("excluir.png").resize((20,20))
        self.__img_delete = ImageTk.PhotoImage(image)        

        delete_professor = ttk.Button(container, width=2, image=self.__img_delete, command=delete_professor_function)
        delete_professor.pack(padx=5, side='left') 

        container_professors = ttk.Frame(root, width=200, style="border.TFrame")
        container_professors.grid(row=4, padx=30, pady=5, sticky='w')

        professor_name = ttk.Label(container_professors, text="Professors:")
        professor_name.pack(pady=10, padx=10)

    def __assemble_schedule(self, professors, save_path, website):
        print(self.__website)
        if not website:
            messagebox.showwarning('Warning',"You haven't inserted an website to scrap!")
            return
        
        if len(professors) == 0:
            messagebox.showerror('Erro', 'You must have at least 1 professor to continue')
            return

        if not save_path:
            messagebox.showwarning('Warning',"You haven't selected a path to save!")
            return            
        
        if not os.path.exists(save_path):
            messagebox.showwarning('Warning',"The selected path doesn't exists!")
            return            

        assembler = EBD_Schedule_Assemble(professors, save_path, website)
        assembler.assemble_EBD_schedule()

    def __action_button(self, root):        
        assemble_schedule = lambda: self.__assemble_schedule(self.__professors_list, self.__save_path, self.__website)

        button = ttk.Button(root, text='Assemble', command=assemble_schedule)
        button.grid(row=5)

def main():
    EBD_Assembler = EBD_Assembler_interface()

if __name__ == '__main__':
    main()
