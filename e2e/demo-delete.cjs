// Один безопасный пример для рисунка 29. Сервер получает только запросы чтения.
const { chromium, expect } = require('@playwright/test');
const fs = require('node:fs');

async function main() {
  const id = process.argv[2];
  if (!/^[1-9]\d*$/.test(id || '')) throw new Error('Введите ID, например: node demo-delete.cjs 6');
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage({ viewport: { width: 1260, height: 900 }, serviceWorkers: 'block' });
    await page.route('**/*', route => {
      const method = route.request().method();
      if (method === 'DELETE') {
        return route.fulfill({ status: 503, json: { error: { message: 'Не удалось удалить заявку' } } });
      }
      return method === 'GET' ? route.continue() : route.abort();
    });
    const url = 'http://localhost:4200/tickets/' + id;
    await page.goto(url);
    await page.getByRole('button', { name: 'Удалить заявку', exact: true }).click({ timeout: 8000 });
    const confirm = page.getByRole('button', { name: 'Подтвердить удаление' });
    await confirm.click();
    await expect(page.locator('.field-error')).toHaveText('Не удалось удалить заявку');
    await expect(page).toHaveURL(url);
    await expect(confirm).toBeEnabled();
    fs.mkdirSync('test-results', { recursive: true });
    await page.locator('main').screenshot({ path: 'test-results/delete-503.png' });
    console.log('DELETE 503 (имитация). Карточка доступна. Снимок: test-results/delete-503.png');
  } finally {
    await browser.close();
  }
}
main().catch(err => { console.error(err); process.exitCode = 1; });
