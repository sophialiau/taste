export type Item = { id: string; image_url: string };
export type State = { total: number; rated: number; unavailable: number; item: Item | null };
async function request<T>(path: string, body?: unknown): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`/api/${path}`, { method: body ? 'POST' : 'GET', headers: body ? { 'Content-Type': 'application/json' } : undefined, body: body ? JSON.stringify(body) : undefined, signal: AbortSignal.timeout(15000) });
  } catch {
    throw new Error('Cannot reach Taste. Check that the backend is running, then retry.');
  }
  if (!response.ok) {
    const error = await response.json().catch(() => ({}));
    throw new Error(error.detail || 'The request failed. Please retry.');
  }
  return response.json();
}
export const api = {
  state: () => request<State>('state'),
  rate: (item_id: string, liked: boolean, operation_id: string) => request<{ operation_id: string; undone: boolean }>('ratings', { item_id, liked, operation_id }),
  undo: (operation_id: string) => request<{ item_id: string }>('undo', { operation_id }),
};
