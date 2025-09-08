import flet as ft
from components.navigation_bar import NavigationBar
from components.return_container import ReturnContainer
import sqlite3
from utils.global_state import global_state
from components.responsive_container import ResponsiveContainer


def get_product(product_id: int | None):
    try:
        connection = sqlite3.connect("estore.db")
        connection.row_factory = sqlite3.Row
        cursor = conn.cursor() if False else connection.cursor()  # defensive, same behavior
        cursor.execute("SELECT * FROM phones WHERE id = ?", (product_id,))
        row = cursor.fetchone()
        return dict(row) if row else None
    except sqlite3.Error as e:
        print(f"Database error: {e}")
        return None


def delete_product(page: ft.Page, id):
    try:
        connection = sqlite3.connect("estore.db")
        connection.row_factory = sqlite3.Row
        cursor = connection.cursor()

        cursor.execute("DELETE FROM phones WHERE id = ?", (id,))
        connection.commit()

        success_snack = ft.SnackBar(ft.Text("Deleted!"), duration=2000, open=True)
        page.overlay.append(success_snack)
        page.go("/home")
    except sqlite3.Error as e:
        print(f"Database error: {e}")


def product_screen(page: ft.Page, product_id: int | None):
    product = get_product(product_id)
    if not product:
        return ReturnContainer(page, [ft.Text("Product not found", color=ft.colors.RED)])

    # ---- helpers for cart qty ----
    def get_cart_map():
        # radi sa novim global_state (dict {id: qty}) ili sa starom listom (fallback)
        if hasattr(global_state, "get_cart_map"):
            return global_state.get_cart_map()
        # fallback: napravi mapu iz liste sa duplikatima
        try:
            from collections import Counter
            return dict(Counter(global_state.cart))
        except Exception:
            return {}

    def get_cart_qty(pid: int) -> int:
        return get_cart_map().get(pid, 0)

    stock_qty = int(product.get("quantity") or 0)

    # referenca na dugme da bismo ga mogli disablovati
    add_btn_ref = ft.Ref[ft.ElevatedButton]()

    def handle_add_to_cart(_, id):
        current_qty = get_cart_qty(id)
        if stock_qty <= 0:
            # nema na stanju
            page.overlay.append(
                ft.SnackBar(
                    ft.Text("Out of stock"),
                    duration=2000,
                    open=True,
                    bgcolor=ft.colors.RED_400,
                )
            )
            page.update()
            return

        if current_qty >= stock_qty:
            # dostignut limit na zalihama
            page.overlay.append(
                ft.SnackBar(
                    ft.Text("You’ve reached the available stock for this item"),
                    duration=2000,
                    open=True,
                    bgcolor=ft.colors.RED_400,
                )
            )
            # ako smo dostigli limit, zakljucaj dugme
            if add_btn_ref.current:
                add_btn_ref.current.disabled = True
            page.update()
            return

        # još uvek ima mesta u zalihama → dodaj 1 komad
        if hasattr(global_state, "add_to_cart"):
            global_state.add_to_cart(id)
        else:
            # fallback ako je ostala stara implementacija
            global_state.handle_cart_item(id)

        # nakon dodavanja, proveri da li smo dosegli limit i eventualno disabluj dugme
        new_qty = get_cart_qty(id)
        if add_btn_ref.current:
            add_btn_ref.current.disabled = (new_qty >= stock_qty)

        page.overlay.append(
            ft.SnackBar(
                ft.Text("Successfully added to Cart"),
                duration=2000,
                open=True,
            )
        )
        page.update()

    # inicijalno stanje dugmeta (disable ako nema na stanju ili već pun limit u korpi)
    initial_disabled = (stock_qty <= 0) or (get_cart_qty(product["id"]) >= stock_qty)

    col = ft.Column(
        controls=[
            # Slika proizvoda
            ft.Container(
                content=ft.Image(
                    src=product["image"],
                    width=260,
                    height=260,
                    fit=ft.ImageFit.CONTAIN,
                ),
                alignment=ft.alignment.center,
                padding=20,
                margin=ft.margin.only(top=20, bottom=10),
                border_radius=16,
            ),

            # Naziv
            ft.Text(
                product["name"],
                weight=ft.FontWeight.W_700,
                size=26,
                text_align=ft.TextAlign.CENTER,
                color=ft.colors.WHITE,
            ),

            # Brend
            ft.Text(
                product["brand"],
                size=16,
                color=ft.colors.GREY_400,
                text_align=ft.TextAlign.CENTER,
            ),

            # Cena
            ft.Text(
                f"${product['price']}.00",
                size=22,
                weight=ft.FontWeight.BOLD,
                color=ft.colors.GREEN_400,
                text_align=ft.TextAlign.CENTER,
            ),

            # Količina (stanje u bazi)
            ft.Text(
                f"QTY: {stock_qty}",
                size=14,
                color=ft.colors.GREY_300,
                text_align=ft.TextAlign.CENTER,
            ),

            # Opis
            ft.Container(
                content=ft.Text(
                    product["description"],
                    size=14,
                    color=ft.colors.GREY_200,
                    text_align=ft.TextAlign.LEFT,
                ),
                padding=ft.padding.symmetric(horizontal=16, vertical=8),
            ),

            # Dugme Add to cart (sa ref + disabled logikom)
            ResponsiveContainer(
                [
                    ft.ElevatedButton(
                        ref=add_btn_ref,
                        text="Add to cart",
                        bgcolor=ft.colors.GREEN_500,
                        color=ft.colors.WHITE,
                        on_click=lambda _, id=product["id"]: handle_add_to_cart(_, id),
                        height=44,
                        expand=True,
                        disabled=initial_disabled,
                        tooltip="Out of stock" if stock_qty <= 0 else None,
                        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12)),
                    ),
                ],
            ),

            # Dugme Back
            ResponsiveContainer(
                [
                    ft.ElevatedButton(
                        "Back",
                        expand=True,
                        on_click=lambda _: page.go("/home"),
                        height=44,
                        style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12)),
                    ),
                ],
            ),

            # Admin akcije (edit/delete)
            ResponsiveContainer(
                [
                    ft.IconButton(
                        icon=ft.icons.EDIT,
                        icon_color=ft.colors.AMBER_300,
                        tooltip="Edit product",
                        on_click=lambda _, id=product["id"]: page.go(f"/edit_product?id={id}"),
                    )
                    if global_state.user.get("is_admin", False)
                    else ft.Container(),
                    ft.IconButton(
                        icon=ft.icons.DELETE_FOREVER_ROUNDED,
                        icon_color=ft.colors.RED_400,
                        tooltip="Delete product",
                        on_click=lambda _, id=product["id"]: delete_product(page, id),
                    )
                    if global_state.user.get("is_admin", False)
                    else ft.Container(),
                ],
            ),
        ],
        alignment=ft.MainAxisAlignment.START,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        spacing=16,
        expand=True,
        scroll=ft.ScrollMode.AUTO,
    )

    return ReturnContainer(page, [col])
