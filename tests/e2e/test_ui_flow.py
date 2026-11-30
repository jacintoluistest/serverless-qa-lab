import os
import uuid
import pytest
from playwright.sync_api import Page, expect

#BASE_URL = os.getenv("BASE_URL", "http://localhost:8080")
BASE_URL="http://serverless-qa-lab-web-2810de.s3-website-us-east-1.amazonaws.com" 

def test_create_and_read_item_e2e(page: Page):
    unique_task = f"Prueba E2E to AWS  - {uuid.uuid4().hex[:6]}"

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