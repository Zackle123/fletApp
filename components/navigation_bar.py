import flet as ft

class NavigationBar(ft.Container):
    def __init__(self, page: ft.Page):
        super().__init__()

        self.content = ft.Row(
            controls=[
                ft.IconButton(
                    ft.icons.HOME,
                    on_click=lambda _: page.go("/home"),
                    icon_color=ft.colors.BLUE_200,
                    tooltip="Početna",
                ),
                ft.IconButton(
                    ft.icons.PERSON,
                    on_click=lambda _: page.go("/profile"),
                    icon_color=ft.colors.BLUE_200,
                    tooltip="Profil",
                ),
                ft.IconButton(
                    ft.icons.SHOPPING_CART,
                    on_click=lambda _: page.go("/cart"),
                    icon_color=ft.colors.BLUE_200,
                    tooltip="Korpa",
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_AROUND,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

        # Transparent background (bez bordera i senke)
        self.padding = ft.padding.only(left=8, right=8, top=6, bottom=10)
        self.bgcolor = ft.colors.TRANSPARENT
        self.border = None
        self.shadow = None
