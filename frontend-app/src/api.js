export function buildApiClient(apiBaseUrl, token) {
  const normalizedBase = apiBaseUrl.replace(/\/$/, '');

  async function request(path, options = {}) {
    const headers = new Headers(options.headers || {});
    if (token) headers.set('Authorization', `Token ${token}`);

    const response = await fetch(`${normalizedBase}${path}`, {
      ...options,
      headers,
    });

    const contentType = response.headers.get('content-type') || '';
    let data = null;
    if (contentType.includes('application/json')) {
      data = await response.json();
    } else if (contentType.includes('application/x-yaml') || contentType.includes('text/plain')) {
      data = await response.text();
    } else if (response.status !== 204) {
      data = await response.text();
    }

    if (!response.ok) {
      const error = new Error('API request failed');
      error.status = response.status;
      error.data = data;
      throw error;
    }

    return data;
  }

  async function requestJson(path, method = 'GET', body = undefined) {
    const headers = { Accept: 'application/json' };
    const options = { method, headers };
    if (body !== undefined) {
      headers['Content-Type'] = 'application/json';
      options.body = JSON.stringify(body);
    }
    return request(path, options);
  }

  async function requestForm(path, formData) {
    return request(path, {
      method: 'POST',
      body: formData,
    });
  }

  async function requestBlob(path) {
    const headers = new Headers();
    if (token) headers.set('Authorization', `Token ${token}`);
    const response = await fetch(`${normalizedBase}${path}`, { headers });
    if (!response.ok) {
      const error = new Error('Blob request failed');
      error.status = response.status;
      error.data = await response.text();
      throw error;
    }
    return {
      blob: await response.blob(),
      filename: getFilenameFromDisposition(response.headers.get('content-disposition')),
    };
  }

  return { request, requestJson, requestForm, requestBlob };
}

export function extractResults(data) {
  if (Array.isArray(data)) return data;
  if (data && Array.isArray(data.results)) return data.results;
  return [];
}

function getFilenameFromDisposition(disposition) {
  if (!disposition) return 'export.yaml';
  const match = disposition.match(/filename="?([^";]+)"?/i);
  return match ? match[1] : 'export.yaml';
}
