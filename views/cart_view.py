import flet as ft, sqlite3
from utils.global_state import global_state
from components.return_container import ReturnContainer
from components.responsive_container import ResponsiveContainer

# ➜ BUY: sada skida onoliko komada koliko je u korpi
def buy_items():
    with sqlite3.connect('estore.db') as conn:
        cursor = conn.cursor()
        cart_map = global_state.get_cart_map()  # {id: qty}
        for product_id, qty in cart_map.items():
            cursor.execute(
                "UPDATE phones SET quantity = quantity - ? WHERE id = ? AND quantity >= ?",
                (qty, product_id, qty),
            )
        conn.commit()
        global_state.handle_empty_cart()

# ➜ Ucitavanje svih artikala iz baze za ID-jeve u cart-u + qty po stavci
def get_all_cart_items():
    ids = global_state.get_cart_ids()  # lista ID-jeva
    if not ids:
        return []
    with sqlite3.connect('estore.db') as conn:
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        placeholders = ",".join("?" * len(ids))
        query = f"SELECT * FROM phones WHERE id IN ({placeholders})"
        cursor.execute(query, ids)
        rows = cursor.fetchall()
        phones = [dict(r) for r in rows]
        cart_map = global_state.get_cart_map()  # {id: qty}
        for p in phones:
            p["qty"] = cart_map.get(p["id"], 0)          # koliko u korpi
            p["stock"] = int(p.get("quantity") or 0)      # stanje u bazi
        return phones

def cart_screen(page: ft.Page):
    page.bgcolor = "#0D0F12"

    phones_col = ft.Column(spacing=12)
    phones_container = ft.Container(content=phones_col, padding=ft.padding.symmetric(12, 8))

    subtotal_text = ft.Text("$0.00", size=16, weight=ft.FontWeight.W_700, color=ft.colors.WHITE)

    def compute_and_render(cart_items):
        subtotal = sum(p["price"] * p.get("qty", 1) for p in cart_items)
        subtotal_text.value = f"${subtotal:.2f}"

    def render_empty_state():
        phones_col.controls.clear()
        phones_col.controls.append(
            ft.Container(
                content=ft.Column(
                    [
                        ft.Icon(ft.icons.SHOPPING_BAG_OUTLINED, size=44, color=ft.colors.GREY_600),
                        ft.Text("Your cart is empty", color=ft.colors.GREY_300, size=16, weight=ft.FontWeight.W_600),
                        ft.Text("Browse products and add what you like.", color=ft.colors.GREY_500, size=13),
                        ft.Container(
                            content=ft.ElevatedButton(
                                "Go to Home",
                                on_click=lambda _: page.go("/home"),
                                height=40,
                                style=ft.ButtonStyle(shape=ft.RoundedRectangleBorder(radius=12)),
                            ),
                            alignment=ft.alignment.center,
                            margin=ft.margin.only(top=10),
                        ),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=8,
                ),
                padding=ft.padding.symmetric(20, 24),
                bgcolor=ft.colors.with_opacity(0.02, ft.colors.WHITE),
                border=ft.border.all(1, ft.colors.with_opacity(0.06, ft.colors.WHITE)),
                border_radius=16,
            )
        )

    def row_controls(phone):
        qty = int(phone.get("qty", 0))
        stock = int(phone.get("stock", 0))

        qty_txt = ft.Text(str(qty), size=14, weight=ft.FontWeight.W_600, color=ft.colors.GREY_200)
        item_total = ft.Text(f"${phone['price'] * qty:.2f}", weight=ft.FontWeight.BOLD, color=ft.colors.GREEN_400, size=14)

        # inc/dec handleri sa LIMITOM
        def inc(_):
            current_qty = global_state.get_cart_map().get(phone["id"], 0)

            # Ako bi povećanje prešlo stock → RED SnackBar
            if current_qty >= stock:
                page.overlay.append(
                    ft.SnackBar(
                        ft.Text("You’ve reached the available stock for this item"),
                        bgcolor=ft.colors.RED_400,
                        duration=2000,
                        open=True,
                    )
                )
                page.update()
                return

            # Dodaj 1 komad
            global_state.add_to_cart(phone["id"])
            new_qty = current_qty + 1

            # Ako smo upravo dosegli limit → AMBER SnackBar (informativno)
            if new_qty == stock:
                page.overlay.append(
                    ft.SnackBar(
                        ft.Text("You’ve reached the maximum quantity for this item"),
                        bgcolor=ft.colors.AMBER_400,
                        duration=2000,
                        open=True,
                    )
                )

            on_load()  # re-render + disable "+" ako je doseglo limit

        def dec(_):
            global_state.remove_one_from_cart(phone["id"])
            on_load()

        def remove_all(_):
            global_state.remove_item(phone["id"])
            on_load()

        # Plus dugme je disabled ako je qty već = stock
        inc_btn = ft.IconButton(
            ft.icons.ADD_CIRCLE_OUTLINE,
            icon_color=ft.colors.GREY_400,
            on_click=inc,
            tooltip="Increase",
            disabled=(qty >= stock),
        )
        dec_btn = ft.IconButton(
            ft.icons.REMOVE_CIRCLE_OUTLINE,
            icon_color=ft.colors.GREY_400,
            on_click=dec,
            tooltip="Decrease",
            disabled=(qty <= 0),
        )

        row = ft.Container(
            content=ft.Row(
                [
                    ft.Container(
                        content=ft.Image(src=phone['image'], width=60, height=60, fit=ft.ImageFit.CONTAIN),
                        width=64, height=64,
                        bgcolor=ft.colors.with_opacity(0.04, ft.colors.WHITE),
                        border_radius=12,
                        alignment=ft.alignment.center,
                    ),
                    ft.Column(
                        [
                            ft.Text(
                                phone['name'],
                                weight=ft.FontWeight.W_600,
                                size=15,
                                color=ft.colors.WHITE,
                                max_lines=1,
                                overflow=ft.TextOverflow.ELLIPSIS
                            ),
                            # Uklonjen tekst "Stock: ..."
                            ft.Text(
                                phone["brand"],
                                color=ft.colors.GREY_500,
                                size=12,
                                max_lines=1,
                                overflow=ft.TextOverflow.ELLIPSIS
                            ),
                        ],
                        spacing=2,
                        expand=True,
                    ),
                    # Qty controls
                    ft.Row(
                        [
                            dec_btn,
                            qty_txt,
                            inc_btn,
                        ],
                        spacing=4,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    ),
                    # total per item
                    ft.Container(
                        content=item_total,
                        padding=ft.padding.symmetric(10, 6),
                        border=ft.border.all(1, ft.colors.with_opacity(0.08, ft.colors.WHITE)),
                        border_radius=999,
                        bgcolor=ft.colors.with_opacity(0.06, ft.colors.WHITE),
                    ),
                    # remove all
                    ft.IconButton(
                        icon=ft.icons.DELETE_FOREVER_ROUNDED,
                        icon_color=ft.colors.RED_400,
                        on_click=remove_all,
                        tooltip="Remove item",
                    ),
                ],
                alignment=ft.MainAxisAlignment.START,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            border=ft.border.all(1, ft.colors.with_opacity(0.06, ft.colors.WHITE)),
            border_radius=12,
            padding=12,
            bgcolor=ft.colors.with_opacity(0.02, ft.colors.WHITE),
        )
        return row

    def render_list(cart_items):
        phones_col.controls.clear()
        for phone in cart_items:
            phones_col.controls.append(row_controls(phone))
        compute_and_render(cart_items)

    def on_load():
        cart_items = get_all_cart_items()
        if not cart_items:
            render_empty_state()
            buy_btn.disabled = True
        else:
            render_list(cart_items)
            buy_btn.disabled = False
        page.update()

    def handle_buy(_):
        # finalna verifikacija pre kupovine: niko ne prelazi stock
        cart_items = get_all_cart_items()
        exceeded = [p for p in cart_items if p["qty"] > p["stock"]]
        if exceeded:
            page.overlay.append(
                ft.SnackBar(
                    ft.Text("Some items exceed available stock. Please adjust quantities."),
                    bgcolor=ft.colors.RED_400,
                    duration=2500,
                    open=True,
                )
            )
            page.update()
            return

        buy_items()
        page.snack_bar = ft.SnackBar(ft.Text("Product/s bought successfully"))
        page.snack_bar.open = True
        page.update()
        page.go("/home")

    # footer sa subtotal + buy
    buy_btn = ft.ElevatedButton('Buy', expand=True, on_click=handle_buy, height=44)
    footer = ResponsiveContainer([
        ft.Container(
            content=ft.Row(
                [
                    ft.Text("Subtotal", color=ft.colors.GREY_300, size=14),
                    ft.Container(expand=True),
                    subtotal_text,
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.padding.symmetric(12, 10),
            bgcolor="#14171B",
            border=ft.border.all(1, ft.colors.with_opacity(0.06, ft.colors.WHITE)),
            border_radius=12,
        ),
        buy_btn,
    ])

    on_load()
    return ReturnContainer(page, [
        ft.Container(
            ft.Text("Phones Cart", size=24, weight=ft.FontWeight.BOLD, color=ft.colors.PRIMARY),
            alignment=ft.alignment.center,
            margin=ft.margin.only(top=40),
        ),
        phones_container,
        footer,
    ])
