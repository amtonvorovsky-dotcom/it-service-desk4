import { provideHttpClient } from '@angular/common/http';
import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { TestBed } from '@angular/core/testing';
import { provideRouter, Router } from '@angular/router';
import { RouterTestingHarness } from '@angular/router/testing';
import { expect, it } from 'vitest';
import { TicketDetail } from './ticket-detail';

it('keeps the card and allows retry when DELETE fails', async () => {
  TestBed.configureTestingModule({
    providers: [
      provideRouter([{ path: 'tickets/:id', component: TicketDetail }]),
      provideHttpClient(),
      provideHttpClientTesting(),
    ],
  });
  const http = TestBed.inject(HttpTestingController);
  const harness = await RouterTestingHarness.create('/tickets/42');
  http.expectOne('/api/tickets/42').flush({
    id: 42, title: 'Настроить рабочее место', status: 'new',
    equipmentId: 101, description: 'Установить ПО',
  });
  http.expectOne('/api/tickets/42/events').flush([]);
  harness.detectChanges();
  const card = harness.routeNativeElement!;
  const click = () => card.querySelector<HTMLButtonElement>('button.danger')!.click();
  click();
  harness.detectChanges();
  click();
  harness.detectChanges();
  const button = card.querySelector<HTMLButtonElement>('button.danger')!;
  expect(button.disabled).toBe(true);
  http.expectOne({ method: 'DELETE', url: '/api/tickets/42' }).flush(
    { error: { message: 'Не удалось удалить заявку' } },
    { status: 503, statusText: 'Service Unavailable' },
  );
  harness.detectChanges();
  expect(TestBed.inject(Router).url).toBe('/tickets/42');
  expect(card.querySelector('h1')?.textContent).toContain('Настроить рабочее место');
  expect(card.querySelector('.field-error')?.textContent).toContain('Не удалось удалить');
  expect(button.disabled).toBe(false);
  http.verify();
});
