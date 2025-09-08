import flet as ft
from components.navigation_bar import NavigationBar

class ReturnContainer(ft.Container):
    def __init__(self, page, controls, **kwargs):
        # ✅ Correctly create GridView
        grid = ft.Column(
            scroll=ft.ScrollMode.AUTO,
            expand=True,
            # height=400,
            # max_extent=400,
            # child_aspect_ratio=0.75,
            spacing=5,
            run_spacing=5,
            controls=controls  # ✅ Pass controls properly
        )

        # ✅ Add navigation bar outside of GridView
        content_layout = ft.Column(
            controls=[
                grid,  # Add GridView
                NavigationBar(page)  # Add navigation bar separately
            ],
            spacing=10,
            expand=True
        )

        # ✅ Properly initialize the container
        super().__init__(
            content=content_layout,  # Use Column to align grid + navbar
            expand=True,
            **kwargs
        )
        
        