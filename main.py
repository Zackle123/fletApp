import flet as ft
from utils.db import db_init
from views.login_view import login_screen
from views.register_view import register_screen
from views.home_view import home_screen
from views.admin.add_product_view import add_product_screen
from views.profile_view import profile_screen
from views.product_view import product_screen
from urllib import parse
from views.cart_view import cart_screen
from views.admin.edit_product_view import edit_product_screen
db_init()

def main(page: ft.Page):
    page.title = "Routes Example"

    def route_change(route):
        page.views.clear()
        page.views.append(
            ft.View(
                "/",
                [
                    login_screen(page)
                ],
            )
        )
        if page.route == "/register":
            page.views.append(
                ft.View(
                    "/register",
                    [
                       register_screen(page)
                    ],
                )
            )
        if page.route == "/home":
            page.views.append(
                ft.View(
                    "/home",
                    [
                       home_screen(page)
                    ],
                )
            )
        if page.route == "/add_product":
            page.views.append(
                ft.View(
                    "/add_product",
                    [
                        add_product_screen(page)
                    ],
                )
            )
        if page.route == "/profile":
            page.views.append(
                ft.View(
                    "/profile",
                    [
                        profile_screen(page)
                    ],
                )
            )
        if page.route.startswith("/product"):
            query_params = page.route.split("?")[1] if "?" in page.route else ""
            params = {key: value[0] for key, value in parse.parse_qs(query_params).items()}
            
            product_id = params.get("id", None)
            page.views.append(
                ft.View(
                    "/product",
                    [
                        product_screen(page, product_id)
                    ],
                )
            )
        if page.route == "/cart":
            page.views.append(
                ft.View(
                    "/cart",
                    [
                        cart_screen(page)
                    ],
                )
            )
            
        if page.route.startswith("/edit_product"):
            query_params = page.route.split("?")[1] if "?" in page.route else ""
            params = {key: value[0] for key, value in parse.parse_qs(query_params).items()}
            
            product_id = params.get("id", None)
            page.views.append(
                ft.View(
                    "/edit_product",
                    [
                        edit_product_screen(page, product_id)
                    ],
                )
            )
        page.update()

    def view_pop(view):
        page.views.pop()
        top_view = page.views[-1]
        page.go(top_view.route)

    page.on_route_change = route_change
    page.on_view_pop = view_pop
    page.go(page.route)


ft.app(main, view=ft.AppView.WEB_BROWSER)

