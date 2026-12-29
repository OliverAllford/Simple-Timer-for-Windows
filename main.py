import json
import os.path
import random
import flet as ft
import flet_audio as fta
import asyncio
from typing import Callable, Awaitable
import time
class TimerText(ft.Container):
    def __init__(self,text,*,font_weight = ft.FontWeight.NORMAL,font_size = 15,letter_spacing = 1, font_color = '#fdfdfd'):
        super().__init__()
        self.content = ft.Text(str(text),color = font_color, weight = font_weight, size = font_size, style = ft.TextStyle(letter_spacing=letter_spacing))
        self.alignment = ft.Alignment.CENTER

class ProgressBarr(ft.Container):
    def __init__(self,time_display_1,time_display_2, heading: TimerText, page: ft.Page):
        super().__init__()
        self.time_display_1 = time_display_1
        self.time_display_2 = time_display_2
        self.page_main = page
        self.audio = fta.Audio(
                    src = 'config//Alarm03.wav',
                    autoplay = False,
                    release_mode = fta.ReleaseMode.LOOP
                )
        self.last_remaining = 0
        self.heading = heading
        self.timer_duration = '0:0:0'
        self.reset_start = False
        self.goflag = 1
        self.timer_duration_int = None
        self.content = ft.Stack(
            controls=[
                ft.ProgressRing(
                value = 0,
                stroke_width = 9,
                color = '#FB9D14',
                bgcolor = '#2a2a2c',
                width = 220,
                height = 220
                ),
                ft.Container(
                    content=ft.Column(
                        controls=[time_display_1, time_display_2],
                        alignment=ft.MainAxisAlignment.CENTER,
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=5
                    ),
                    width=220,
                    height=220,
                    alignment=ft.Alignment.CENTER,
                    padding = ft.Padding.all(50)
                )
            ]
        )
        self.alignment = ft.Alignment.TOP_CENTER
    async def set_time(self,timer_duration,timer_name,value_progress = 1):
        self.timer_duration = timer_duration
        self.timer_name = timer_name
        self.content.controls[1].content.controls[0] = TimerText(timer_duration,font_size=24,font_weight=ft.FontWeight.BOLD)
        self.content.controls[1].content.controls[1] = TimerText(timer_duration,font_size=14, font_weight= ft.FontWeight.BOLD, font_color='#dfdfdf')
        self.content.controls[0].value = value_progress
        self.heading.content.value = timer_name
        self.parts = list(map(int, self.timer_duration.split(":")))
        self.initial_seconds_timer = self.parts[0] * 3600 + self.parts[1] * 60 + self.parts[2]
        self.total_seconds_timer = self.initial_seconds_timer
        self.start_timer = None
        self.heading.update()
        self.update()
    async def tik_tak(self,start_time,total_seconds,initial):
        last_remaining = -1
        remaining = 0
        while self.goflag == 1:
            elapsed = time.monotonic() - start_time
            remaining = max(0, round(total_seconds - elapsed))

            if remaining != last_remaining:
                last_remaining = remaining
                self.content.controls[0].value = remaining / initial
                minutes, sec = divmod(remaining, 60)
                hours, minutes = divmod(minutes, 60)
                self.content.controls[1].content.controls[1].content.value = (
                    f"{hours:02d}:{minutes:02d}:{sec:02d}"
                )
                self.update()

            if remaining == 0:
                self.reset_start = True
                self.content.controls[1].content.controls[1].content.value = (
                    f"Время вышло!"
                )
                self.update()
                await self.page_main.window.to_front()
                await self.audio.play()
                break

            # Спим ровно до наступления следующей целой секунды
            next_tick = start_time + (total_seconds - remaining + 1)
            await asyncio.sleep(max(0.01, next_tick - time.monotonic()))
        else:
            self.last_remaining = remaining
            self.update()

    async def handle_timer(self):
        self.start_timer = time.monotonic()
        if self.goflag == 1:
            self.content.controls[0].value = self.last_remaining/self.initial_seconds_timer
            await self.tik_tak(self.start_timer,self.total_seconds_timer,self.initial_seconds_timer)
            self.update()
        if self.goflag == 2:
            self.start_timer = time.monotonic()
            self.total_seconds_timer = self.last_remaining
            self.content.controls[0].value = self.last_remaining / self.initial_seconds_timer
            self.update()
        if self.goflag == 3:
            await self.set_time(self.timer_duration,self.timer_name)
            self.update()
class HeadingText(ft.Text):
    def __init__(self,text):
        super().__init__()
        self.value = text
        self.color = '#fdfdfd'
        self.size = 15
        self.weight = ft.FontWeight.BOLD

class ListText(HeadingText):
    def __init__(self,text):
        super().__init__(text)
        self.size = 13
        self.weight = ft.FontWeight.NORMAL

class TimerButton(ft.Container):

    def __init__(self,text,progress_bar:ProgressBarr,active_list,start_button: ft.Container = None):
        super().__init__()
        self.start_button = start_button
        self.pogress_bar = progress_bar
        self.active_list = active_list
        self.color_start_button = '#a26000'
        self.color_base_button = '#1b1b1d'
        self.color_pause_button = '#341f04'
        self.color_pause_font = '#ad8a6b'
        self.text_test = text
        if self.text_test == 'Старт':
            self.color_base_button = self.color_start_button
        self.content = ft.Button(TimerText(self.text_test,font_size=14,font_weight=ft.FontWeight.BOLD), style = ft.ButtonStyle(shape= ft.CircleBorder(), padding=10,bgcolor=self.color_base_button), width = 70, height = 70, on_click = self.clicked)
        self.alignment = ft.Alignment.CENTER
        self.vertical_alignment = ft.CrossAxisAlignment.CENTER

    async def clicked(self):
        print(f'{self.text_test} - clicked')
        if self.text_test == 'Старт':
            self.pogress_bar.reset_start = False
            self.active_list.disabled = True
            self.active_list.update()
            self.pogress_bar.goflag = 1
            self.pogress_bar.audio.release_mode = fta.ReleaseMode.LOOP
            self.pogress_bar.audio.update()
            self.text_test = 'Пауза'
            self.content = ft.Button(TimerText(self.text_test, font_size=14, font_weight=ft.FontWeight.BOLD),style=ft.ButtonStyle(shape=ft.CircleBorder(), padding=10, bgcolor=self.color_pause_button), width=70, height=70, on_click=self.clicked)
            self.update()
            await self.pogress_bar.handle_timer()
        elif self.text_test == 'Пауза' and self.pogress_bar.reset_start != True:
            self.active_list.disabled = False
            self.active_list.update()
            self.pogress_bar.goflag = 2
            self.text_test = 'Старт'
            self.content = ft.Button(TimerText(self.text_test, font_size=14, font_weight=ft.FontWeight.BOLD),style=ft.ButtonStyle(shape=ft.CircleBorder(), padding=10, bgcolor= self.color_start_button), width=70, height=70, on_click=self.clicked)
            self.update()
        elif self.text_test == 'Стоп' and self.start_button:
            self.active_list.disabled = False
            self.active_list.update()
            self.pogress_bar.goflag = 3
            self.pogress_bar.audio.release_mode = fta.ReleaseMode.STOP
            self.pogress_bar.audio.update()
            self.start_button.text_test = 'Старт'
            self.start_button.content =  ft.Button(TimerText(self.start_button.text_test, font_size=14, font_weight=ft.FontWeight.BOLD),style=ft.ButtonStyle(shape=ft.CircleBorder(), padding=10, bgcolor= self.color_start_button), width=70, height=70, on_click=self.start_button.clicked)
            await self.pogress_bar.set_time(self.pogress_bar.timer_duration,self.pogress_bar.timer_name)
            self.pogress_bar.reset_start = True
            self.pogress_bar.update()
            self.start_button.update()

class HeaderList(ft.Container):
    def __init__(self, first_head: str, second_head: str):
        super().__init__()
        self.content = ft.Row(
            controls = [HeadingText(first_head),HeadingText(second_head)],
            alignment = ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER
        )
        self.height = 40
        self.bgcolor = '#1b1b1d'
        self.alignment = ft.Alignment.CENTER
        self.padding = ft.Padding.symmetric(horizontal=10)
        self.border_radius = 5

class HeadStack(ft.Container):
    def __init__(self,ring_group: ft.Container,buttons: ft.Container):
        super().__init__()
        self.content = ft.Stack(
            width = 400,
            height = 270,
            controls = [ring_group,buttons],
        )
        self.padding = ft.Padding.only(left=10,right=10, bottom=5,top = 5)
        self.alignment = ft.Alignment.CENTER

class ButtonsContainer(ft.Container):
    def __init__(self,button_start,button_stop_pause):
        super().__init__()
        self.content = ft.Row(
            controls = [button_stop_pause,button_start],
            alignment = ft.MainAxisAlignment.SPACE_BETWEEN
            )
        self.left = 0
        self.right = 0
        self. bottom = 0

class CheckRightButton(ft.GestureDetector):
    def __init__(self,item_list,right_click_func,key_to_delete):
        super().__init__()
        self.content = item_list
        self.initial_corutine = right_click_func
        self.key_to_delete = key_to_delete
        self.on_secondary_tap = self.delet_timer_helper
    async def delet_timer_helper(self):
        await self.initial_corutine(self.key_to_delete)


class ItemList(ft.Container):
    def __init__(self,progress_bar:ProgressBarr, timer_name: str = 'Undefined', timer_duration: str = 'Undefined',):
        super().__init__()
        self.progress_bar = progress_bar
        self.timer_duration = timer_duration
        self.timer_name = timer_name
        self.content = ft.Row(
            controls=[ListText(timer_name), ListText(timer_duration)],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER
        )
        self.height = 45
        self.bgcolor = '#1b1b1d'
        self.alignment = ft.Alignment.CENTER
        self.padding = ft.Padding.symmetric(horizontal = 10)
        self.border_radius = 5
        self.on_click = self.cliked
        self.ink = True
    async def cliked(self):
        await self.progress_bar.set_time(self.timer_duration,self.timer_name)
    async def delete_me(self):
        self.content = None

class AdditionalItem(ItemList):
    def __init__(self,changable_list,add_timer,progress_bar):
        super().__init__(progress_bar)
        self.height = 40
        self.content.controls = ListText('Добавить таймер')
        self.content.alignment = ft.MainAxisAlignment.CENTER
        self.object_to_change = changable_list
        self.on_click = add_timer


class ActiveList(ft.Container):
    def __init__(self,head_first:str, head_second:str, page: ft.Page,progress_bar:ProgressBarr):
        super().__init__()
        self.disabled = False
        self.progress_bar = progress_bar
        self.heading_title = (head_first,head_second)
        self.prefs = ft.SharedPreferences()
        self.main_page = page
        self.content = ft.Column(
            controls = [],
            spacing = 4,
            scroll = ft.ScrollMode.AUTO
        )
        self.expand = True

    async def update_timer(self):
        keys = await self.prefs.get_keys("")
        self.content.controls.clear()
        self.content.controls.append(HeaderList(*self.heading_title))
        self.content.controls.append(AdditionalItem(self,self.add_timer,self.progress_bar))
        if keys:
            for key in keys:
                value = await self.prefs.get(key)
                self.content.controls.insert(-1, CheckRightButton(ItemList(self.progress_bar,key, value),self.delete_timer, key))


    async def add_timer(self):
        async def create_new_timer(name: str, hours: int, minutes: int, seconds: int):
            self.new_timer_name = str(name)[0:30]
            self.new_timer_duration = f'{str(hours).zfill(2)}:{str(minutes).zfill(2)}:{str(seconds).zfill(2)}'
            await self.prefs.set(self.new_timer_name,self.new_timer_duration)
            await self.update_timer()
            self.page.update()


        timer_dialog = TimerDialog(on_submit=create_new_timer)
        self.page.show_dialog(timer_dialog)

    async def delete_timer(self,key_of_timer):
        await self.prefs.remove(key_of_timer)
        await self.update_timer()


class TimerDialog(ft.AlertDialog):
    def __init__(
        self,
        # Коллбэк принимает асинхронную функцию (возвращает Awaitable[None])
        on_submit: Callable[[str, int, int, int], Awaitable[None]] | None = None):
        super().__init__(modal=True)
        self.bgcolor = '#1b1b1d'
        self.on_submit = on_submit
        self.name_input = ft.TextField(
            label="Название таймера",
            hint_text="Например: Тренировка",
            autofocus=True,
            label_style= ft.TextStyle(color="#938F99", size=18),

            border = {
            ft.ControlState.DEFAULT: ft.OutlineInputBorder(
                side=ft.BorderSide(color='#938F99'),
            ),
            ft.ControlState.FOCUSED: ft.OutlineInputBorder(
                side=ft.BorderSide(width=2, color='#938F99'),
            ),
        }
        )

        self.hours_dropdown = self._create_time_dropdown(24, "00", "ЧЧ")
        self.minutes_dropdown = self._create_time_dropdown(60, "05", "ММ")
        self.seconds_dropdown = self._create_time_dropdown(60, "00", "СС")
        self.create_button = ft.FilledButton(
            content=ListText("Создать"),
            style=ft.ButtonStyle(
                bgcolor={
                    ft.ControlState.HOVERED: '#666666',
                    ft.ControlState.DEFAULT: '#55575C',
                }),
            on_click=self._handle_save
        )

        self.title = ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.Text("Новый таймер", weight=ft.FontWeight.BOLD),
                ft.IconButton(
                    icon=ft.Icons.CLOSE,
                    tooltip="Закрыть",
                    on_click=self._handle_cancel,
                ),
            ],
        )
        self.content = ft.Column(
            tight=True,
            spacing=15,
            controls=[
                self.name_input,
                ft.Text("Длительность:", size=14),
                ft.Row(
                    alignment=ft.MainAxisAlignment.CENTER,
                    controls=[
                        self.hours_dropdown,
                        ft.Text(":", size=20, weight=ft.FontWeight.BOLD),
                        self.minutes_dropdown,
                        ft.Text(":", size=20, weight=ft.FontWeight.BOLD),
                        self.seconds_dropdown,
                    ],
                ),
            ],
        )
        self.actions = [
            ft.TextButton(content=ListText("Отмена"),
                          style=ft.ButtonStyle(
                              bgcolor={
                                  ft.ControlState.HOVERED: '#282828',
                                  ft.ControlState.DEFAULT: '#1b1b1d',
                              }),
                          on_click=self._handle_cancel),
            self.create_button,
        ]
        self.actions_alignment = ft.MainAxisAlignment.END

    def _create_time_dropdown(self, max_val: int, default_val: str, label: str) -> ft.Dropdown:
        #Создает выпадающий список (конструктор контрола всегда синхронный).
        return ft.Dropdown(
            label=label,
            value=default_val,
            width=90,
            options=[
                ft.dropdown.Option(f"{i:02d}") for i in range(max_val)
            ],
            on_select=self._validate_time,
        )

    async def _validate_time(self, e=None):
        #Асинхронная проверка выбранного времени.
        h = int(self.hours_dropdown.value or 0)
        m = int(self.minutes_dropdown.value or 0)
        s = int(self.seconds_dropdown.value or 0)

        self.create_button.disabled = (h == 0 and m == 0 and s == 0)
        if self.page:
            self.create_button.update()

    async def reset(self):
        #Асинхронный сброс полей формы.
        self.name_input.value = ""
        self.hours_dropdown.value = "00"
        self.minutes_dropdown.value = "05"
        self.seconds_dropdown.value = "00"
        await self._validate_time()

    async def _handle_cancel(self, e):
        #Асинхронное закрытие окна по кнопкам 'Закрыть' и 'Отмена'.
        await self.reset()
        if self.page:
            self.page.pop_dialog()

    async def _handle_save(self, e):
        #Асинхронная передача данных в коллбэк и закрытие окна.
        h = int(self.hours_dropdown.value)
        m = int(self.minutes_dropdown.value)
        s = int(self.seconds_dropdown.value)
        name = self.name_input.value.strip() or "Без названия"

        if self.on_submit:
            await self.on_submit(name, h, m, s)

        await self.reset()
        if self.page:
            self.page.pop_dialog()



async def main_window(page: ft.Page):
    page.window.width = 450
    page.window.height = 650
    page.window.resizable = False
    page.window.icon = os.path.abspath('config/timer_icon_2512.ico')
    page.window.maximizable = False
    page.bgcolor = '#010101'
    page.fonts = {
        'Orchidea': 'fonts/orchidea-pro-14.ttf'
    }
    page.theme = ft.Theme(font_family='Orchidea')
    page.vertical_alignment = ft.Alignment.CENTER
    page.update()
    await page.window.center()
    page.update()
    page.window.visible = True
    page.title = 'Timer'
    main_text = TimerText('Выберите таймер',font_weight=ft.FontWeight.BOLD, font_size= 20)
    timer_time_left = TimerText('00:00:00', font_size=24,font_weight=ft.FontWeight.BOLD)
    timer_initial_time = TimerText('00:00:00', font_size=14, font_weight= ft.FontWeight.BOLD, font_color='#dfdfdf')
    progress_bar = ProgressBarr(timer_time_left,timer_initial_time,main_text,page)

    timer_list = ActiveList('Название','Таймер',page,progress_bar)
    start_button = TimerButton('Старт',progress_bar,timer_list)
    stop_button = TimerButton('Стоп',progress_bar, timer_list,start_button=start_button)
    await timer_list.update_timer()
    timer_ring = HeadStack(progress_bar,ButtonsContainer(start_button,stop_button))
    page.add(main_text,timer_ring,timer_list)




if __name__ == '__main__':
    ft.run(main_window,view=ft.AppView.FLET_APP_HIDDEN)