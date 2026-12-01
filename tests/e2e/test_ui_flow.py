import os
import uuid
from playwright.sync_api import Page, expect

BASE_URL = os.getenv(
    "BASE_URL",
    "http://serverless-qa-lab-web-2810de.s3-website-us-east-1.amazonaws.com",
)


def _create_item(page: Page, title: str, priority: str = "High") -> None:
    page.goto(BASE_URL)
    page.get_by_test_id("title-input").fill(title)
    page.get_by_test_id("priority-select").select_option(priority)
    page.get_by_test_id("submit-btn").click()
    row = page.locator("tr", has_text=title)
    expect(row).to_be_visible(timeout=5000)


def test_create_and_read_item_e2e(page: Page):
    unique_task = f"Prueba E2E to AWS - {uuid.uuid4().hex[:6]}"

    # 1. Navegar a la aplicación
    page.goto(BASE_URL)

    # 2. Llenar el formulario (interactúa con ms_writer)
    page.get_by_test_id("title-input").fill(unique_task)
    page.get_by_test_id("priority-select").select_option("High")
    page.get_by_test_id("submit-btn").click()

    # 3. Validar que la tabla se actualiza y muestra el registro (interactúa con ms_reader)
    table_body = page.get_by_test_id("items-table-body")
    expect(table_body).to_contain_text(unique_task, timeout=5000)
    expect(table_body).to_contain_text("High")


def test_cancel_delete_item_e2e(page: Page):
    unique_task = f"E2E Cancel Delete - {uuid.uuid4().hex[:6]}"
    _create_item(page, unique_task, priority="Medium")

    row = page.locator("tr", has_text=unique_task)
    delete_btn = row.get_by_role("button", name="Borrar")

    # Rechazar la confirmación del navegador
    page.once("dialog", lambda dialog: dialog.dismiss())
    delete_btn.click()

    # El registro debe seguir visible en la tabla
    expect(row).to_be_visible()


def test_delete_item_e2e(page: Page):
    unique_task = f"E2E Delete Item - {uuid.uuid4().hex[:6]}"
    _create_item(page, unique_task, priority="High")

    row = page.locator("tr", has_text=unique_task)
    delete_btn = row.get_by_role("button", name="Borrar")

    # Aceptar la confirmación del navegador y ejecutar DELETE /items/{id}
    page.once("dialog", lambda dialog: dialog.accept())
    delete_btn.click()

    # Validar que el registro se elimina de la UI
    expect(row).not_to_be_visible(timeout=5000)