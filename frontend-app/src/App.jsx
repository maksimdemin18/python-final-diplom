import { useEffect, useMemo, useState } from 'react';
import { buildApiClient, extractResults } from './api';

const DEFAULT_API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1';
const NAV_ITEMS = [
  { key: 'dashboard', label: 'Обзор' },
  { key: 'catalog', label: 'Каталог' },
  { key: 'cart', label: 'Корзина' },
  { key: 'contacts', label: 'Контакты' },
  { key: 'orders', label: 'Заказы' },
  { key: 'shop', label: 'Магазин' },
  { key: 'admin', label: 'Администрирование' },
];

function App() {
  const [apiBaseUrl, setApiBaseUrl] = useState(localStorage.getItem('api_base_url') || DEFAULT_API_BASE_URL);
  const [token, setToken] = useState(localStorage.getItem('api_token') || '');
  const [activeTab, setActiveTab] = useState('dashboard');
  const [user, setUser] = useState(null);
  const [authMessage, setAuthMessage] = useState('');
  const [globalError, setGlobalError] = useState('');
  const [taskId, setTaskId] = useState('');

  const api = useMemo(() => buildApiClient(apiBaseUrl, token), [apiBaseUrl, token]);
  const backendOrigin = apiBaseUrl.replace(/\/api\/v1\/?$/, '');

  useEffect(() => {
    localStorage.setItem('api_base_url', apiBaseUrl);
  }, [apiBaseUrl]);

  useEffect(() => {
    if (token) {
      localStorage.setItem('api_token', token);
    } else {
      localStorage.removeItem('api_token');
    }
  }, [token]);

  useEffect(() => {
    async function loadProfile() {
      if (!token) {
        setUser(null);
        return;
      }
      try {
        const data = await api.requestJson('/profile/me/');
        setUser(data);
        setGlobalError('');
      } catch (error) {
        setUser(null);
        setToken('');
        setGlobalError(formatError(error));
      }
    }
    loadProfile();
  }, [api, token]);

  function logout() {
    setToken('');
    setUser(null);
    setAuthMessage('Выход выполнен.');
  }

  async function handleLogin(credentials) {
    try {
      const data = await api.requestJson('/auth/login/', 'POST', credentials);
      setToken(data.token);
      setAuthMessage('Вход выполнен успешно.');
      setGlobalError('');
    } catch (error) {
      setAuthMessage('');
      setGlobalError(formatError(error));
    }
  }

  async function handleRegister(payload) {
    try {
      const data = await api.requestJson('/auth/register/', 'POST', payload);
      setAuthMessage(data.detail || 'Пользователь зарегистрирован.');
      setGlobalError('');
    } catch (error) {
      setAuthMessage('');
      setGlobalError(formatError(error));
    }
  }

  async function handleConfirmEmail(payload) {
    try {
      const data = await api.requestJson('/auth/confirm-email/', 'POST', payload);
      setAuthMessage(data.detail || 'Email подтверждён.');
      setGlobalError('');
    } catch (error) {
      setAuthMessage('');
      setGlobalError(formatError(error));
    }
  }

  async function handleResetPassword(payload) {
    try {
      const data = await api.requestJson('/auth/password-reset/', 'POST', payload);
      setAuthMessage(data.detail || 'Письмо для сброса пароля отправлено.');
      setGlobalError('');
    } catch (error) {
      setAuthMessage('');
      setGlobalError(formatError(error));
    }
  }

  async function handleResetPasswordConfirm(payload) {
    try {
      const data = await api.requestJson('/auth/password-reset/confirm/', 'POST', payload);
      setAuthMessage(data.detail || 'Пароль изменён.');
      setGlobalError('');
    } catch (error) {
      setAuthMessage('');
      setGlobalError(formatError(error));
    }
  }

  return (
    <div className="app-shell">
      <aside className="sidebar">
        <div>
          <p className="eyebrow">Procurement Platform</p>
          <h1>Frontend Console</h1>
          <p className="sidebar-text">
            Отдельное SPA-приложение для работы с backend API, заказами, каталогом, импортом и администрированием.
          </p>
        </div>

        <div className="sidebar-card">
          <label className="field-label">API base URL</label>
          <input value={apiBaseUrl} onChange={(event) => setApiBaseUrl(event.target.value)} />
          <label className="field-label">Token</label>
          <input value={token} onChange={(event) => setToken(event.target.value)} placeholder="DRF token" />
          <div className="sidebar-actions">
            <button className="btn btn-secondary" onClick={logout}>Очистить token</button>
          </div>
        </div>

        <nav className="nav-list">
          {NAV_ITEMS.map((item) => {
            if (item.key === 'shop' && user?.type !== 'shop') return null;
            if (item.key === 'admin' && !user?.is_staff) return null;
            return (
              <button
                key={item.key}
                className={`nav-item ${activeTab === item.key ? 'nav-item-active' : ''}`}
                onClick={() => setActiveTab(item.key)}
              >
                {item.label}
              </button>
            );
          })}
        </nav>

        <div className="sidebar-card compact">
          <h3>Сервисы</h3>
          <a href={backendOrigin} target="_blank" rel="noreferrer">Backend API root</a>
          <a href={`${backendOrigin}/api/schema/swagger-ui/`} target="_blank" rel="noreferrer">Swagger UI</a>
          <a href={`${backendOrigin}/admin/`} target="_blank" rel="noreferrer">Django Admin</a>
          <a href="http://localhost:8025/" target="_blank" rel="noreferrer">MailHog</a>
        </div>
      </aside>

      <main className="content">
        <header className="content-header">
          <div>
            <p className="eyebrow">Текущий пользователь</p>
            <h2>{user ? user.email : 'Гость'}</h2>
            <p className="content-subtitle">
              {user ? `${user.type}${user.is_staff ? ' · admin' : ''}${user.email_confirmed ? ' · email confirmed' : ' · email not confirmed'}` : 'Выполните вход для работы с защищёнными разделами.'}
            </p>
          </div>
          <div className="header-status">
            {authMessage ? <div className="notice success">{authMessage}</div> : null}
            {globalError ? <div className="notice error">{globalError}</div> : null}
          </div>
        </header>

        {activeTab === 'dashboard' && (
          <DashboardView
            user={user}
            onLogin={handleLogin}
            onRegister={handleRegister}
            onConfirmEmail={handleConfirmEmail}
            onResetPassword={handleResetPassword}
            onResetPasswordConfirm={handleResetPasswordConfirm}
          />
        )}
        {activeTab === 'catalog' && <CatalogView api={api} token={token} />}
        {activeTab === 'cart' && <CartView api={api} token={token} setGlobalError={setGlobalError} />}
        {activeTab === 'contacts' && <ContactsView api={api} token={token} setGlobalError={setGlobalError} />}
        {activeTab === 'orders' && <OrdersView api={api} token={token} setGlobalError={setGlobalError} />}
        {activeTab === 'shop' && user?.type === 'shop' && (
          <ShopView api={api} token={token} taskId={taskId} setTaskId={setTaskId} setGlobalError={setGlobalError} />
        )}
        {activeTab === 'admin' && user?.is_staff && (
          <AdminView api={api} token={token} taskId={taskId} setTaskId={setTaskId} setGlobalError={setGlobalError} />
        )}
      </main>
    </div>
  );
}

function DashboardView({ user, onLogin, onRegister, onConfirmEmail, onResetPassword, onResetPasswordConfirm }) {
  const [loginForm, setLoginForm] = useState({ email: 'buyer@example.com', password: 'Buyer12345' });
  const [registerForm, setRegisterForm] = useState({
    email: '',
    password: '',
    password2: '',
    first_name: '',
    last_name: '',
    company: '',
    position: '',
  });
  const [confirmForm, setConfirmForm] = useState({ email: '', token: '' });
  const [resetRequestForm, setResetRequestForm] = useState({ email: '' });
  const [resetConfirmForm, setResetConfirmForm] = useState({ email: '', token: '', new_password: '' });

  return (
    <div className="page-grid two-columns">
      <Card title="Вход и регистрация" subtitle="Buyer / shop / admin используют один и тот же backend API.">
        <FormGrid>
          <Field label="Email">
            <input value={loginForm.email} onChange={(event) => setLoginForm({ ...loginForm, email: event.target.value })} />
          </Field>
          <Field label="Пароль">
            <input type="password" value={loginForm.password} onChange={(event) => setLoginForm({ ...loginForm, password: event.target.value })} />
          </Field>
        </FormGrid>
        <div className="actions-row">
          <button className="btn" onClick={() => onLogin(loginForm)}>Войти</button>
        </div>
        <hr className="separator" />
        <FormGrid>
          <Field label="Email"><input value={registerForm.email} onChange={(event) => setRegisterForm({ ...registerForm, email: event.target.value })} /></Field>
          <Field label="Имя"><input value={registerForm.first_name} onChange={(event) => setRegisterForm({ ...registerForm, first_name: event.target.value })} /></Field>
          <Field label="Фамилия"><input value={registerForm.last_name} onChange={(event) => setRegisterForm({ ...registerForm, last_name: event.target.value })} /></Field>
          <Field label="Компания"><input value={registerForm.company} onChange={(event) => setRegisterForm({ ...registerForm, company: event.target.value })} /></Field>
          <Field label="Должность"><input value={registerForm.position} onChange={(event) => setRegisterForm({ ...registerForm, position: event.target.value })} /></Field>
          <Field label="Пароль"><input type="password" value={registerForm.password} onChange={(event) => setRegisterForm({ ...registerForm, password: event.target.value })} /></Field>
          <Field label="Повтор пароля"><input type="password" value={registerForm.password2} onChange={(event) => setRegisterForm({ ...registerForm, password2: event.target.value })} /></Field>
        </FormGrid>
        <div className="actions-row">
          <button className="btn btn-secondary" onClick={() => onRegister(registerForm)}>Зарегистрировать buyer</button>
        </div>
      </Card>

      <Card title="Email и пароль" subtitle="Токены подтверждения и сброса берутся из MailHog.">
        <FormGrid>
          <Field label="Email для подтверждения"><input value={confirmForm.email} onChange={(event) => setConfirmForm({ ...confirmForm, email: event.target.value })} /></Field>
          <Field label="UUID token"><input value={confirmForm.token} onChange={(event) => setConfirmForm({ ...confirmForm, token: event.target.value })} /></Field>
        </FormGrid>
        <div className="actions-row">
          <button className="btn btn-secondary" onClick={() => onConfirmEmail(confirmForm)}>Подтвердить email</button>
        </div>
        <hr className="separator" />
        <FormGrid>
          <Field label="Email для сброса"><input value={resetRequestForm.email} onChange={(event) => setResetRequestForm({ ...resetRequestForm, email: event.target.value })} /></Field>
        </FormGrid>
        <div className="actions-row">
          <button className="btn btn-secondary" onClick={() => onResetPassword(resetRequestForm)}>Запросить сброс пароля</button>
        </div>
        <hr className="separator" />
        <FormGrid>
          <Field label="Email"><input value={resetConfirmForm.email} onChange={(event) => setResetConfirmForm({ ...resetConfirmForm, email: event.target.value })} /></Field>
          <Field label="UUID token"><input value={resetConfirmForm.token} onChange={(event) => setResetConfirmForm({ ...resetConfirmForm, token: event.target.value })} /></Field>
          <Field label="Новый пароль"><input type="password" value={resetConfirmForm.new_password} onChange={(event) => setResetConfirmForm({ ...resetConfirmForm, new_password: event.target.value })} /></Field>
        </FormGrid>
        <div className="actions-row">
          <button className="btn btn-secondary" onClick={() => onResetPasswordConfirm(resetConfirmForm)}>Подтвердить новый пароль</button>
        </div>
      </Card>

      <Card title="Профиль" subtitle="Часть полей доступна только после входа.">
        {user ? <JsonBlock data={user} /> : <EmptyState text="Войдите, чтобы увидеть данные текущего пользователя." />}
      </Card>

      <Card title="Демо-аккаунты" subtitle="Для быстрого запуска сценариев buyer / shop / admin.">
        <ul className="plain-list">
          <li><strong>buyer@example.com</strong> / Buyer12345</li>
          <li><strong>shop@example.com</strong> / Shop12345</li>
          <li><strong>admin@example.com</strong> / Admin12345</li>
        </ul>
      </Card>
    </div>
  );
}

function CatalogView({ api, token }) {
  const [filters, setFilters] = useState({ search: '', category: '', shop: '' });
  const [products, setProducts] = useState([]);
  const [categories, setCategories] = useState([]);
  const [selectedProduct, setSelectedProduct] = useState(null);
  const [cartForm, setCartForm] = useState({ product_info: '', quantity: 1 });
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');

  useEffect(() => {
    loadCategories();
    loadProducts();
  }, []);

  async function loadCategories() {
    try {
      const data = await api.requestJson('/categories/');
      setCategories(extractResults(data));
    } catch (err) {
      setError(formatError(err));
    }
  }

  async function loadProducts() {
    try {
      const params = new URLSearchParams();
      if (filters.search) params.set('search', filters.search);
      if (filters.category) params.set('category', filters.category);
      if (filters.shop) params.set('shop', filters.shop);
      const data = await api.requestJson(`/products/${params.toString() ? `?${params.toString()}` : ''}`);
      const items = extractResults(data);
      setProducts(items);
      setSelectedProduct(items[0] || null);
      setError('');
    } catch (err) {
      setError(formatError(err));
    }
  }

  async function loadProductDetail(id) {
    try {
      const data = await api.requestJson(`/products/${id}/`);
      setSelectedProduct(data);
      setError('');
    } catch (err) {
      setError(formatError(err));
    }
  }

  async function addToCart(productId) {
    if (!token) {
      setError('Сначала выполните вход buyer-пользователем.');
      return;
    }
    try {
      await api.requestJson('/basket/', 'POST', {
        product_info: Number(productId),
        quantity: Number(cartForm.quantity),
      });
      setMessage('Товар добавлен в корзину.');
      setError('');
    } catch (err) {
      setError(formatError(err));
    }
  }

  return (
    <div className="page-grid catalog-layout">
      <Card title="Фильтры каталога" subtitle="Список предложений магазинов (`ProductInfo`).">
        <FormGrid>
          <Field label="Поиск">
            <input value={filters.search} onChange={(event) => setFilters({ ...filters, search: event.target.value })} placeholder="Например, iPhone" />
          </Field>
          <Field label="Category ID">
            <input value={filters.category} onChange={(event) => setFilters({ ...filters, category: event.target.value })} placeholder="Например, 1" />
          </Field>
          <Field label="Shop ID">
            <input value={filters.shop} onChange={(event) => setFilters({ ...filters, shop: event.target.value })} placeholder="Например, 1" />
          </Field>
          <Field label="Количество для добавления">
            <input type="number" min="1" value={cartForm.quantity} onChange={(event) => setCartForm({ ...cartForm, quantity: event.target.value })} />
          </Field>
        </FormGrid>
        <div className="actions-row">
          <button className="btn" onClick={loadProducts}>Обновить список</button>
        </div>
        <div className="meta-block">
          <strong>Категории:</strong>
          <div className="tag-list">
            {categories.map((category) => (
              <span key={category.id} className="tag">{category.id} · {category.name}</span>
            ))}
          </div>
        </div>
        {message ? <div className="notice success">{message}</div> : null}
        {error ? <div className="notice error">{error}</div> : null}
      </Card>

      <Card title="Список товаров" subtitle={`Найдено: ${products.length}`}>
        <div className="list-panel">
          {products.map((product) => (
            <button key={product.id} className={`list-item ${selectedProduct?.id === product.id ? 'list-item-active' : ''}`} onClick={() => loadProductDetail(product.id)}>
              <span className="list-item-title">{product.name}</span>
              <span className="list-item-subtitle">{product.shop} · {product.price} ₽ · остаток {product.quantity}</span>
            </button>
          ))}
          {!products.length ? <EmptyState text="Пока нет товарных предложений. Выполните seed_demo_data или импорт каталога shop-пользователем." /> : null}
        </div>
      </Card>

      <Card title="Карточка товара" subtitle="Детализация отдельного предложения магазина.">
        {selectedProduct ? (
          <>
            <h3 className="product-title">{selectedProduct.name}</h3>
            <p className="muted">{selectedProduct.description || 'Описание отсутствует.'}</p>
            <div className="stats-grid">
              <Stat label="Shop" value={selectedProduct.shop} />
              <Stat label="Category" value={selectedProduct.category || '—'} />
              <Stat label="Price" value={`${selectedProduct.price} ₽`} />
              <Stat label="RRC" value={selectedProduct.price_rrc ? `${selectedProduct.price_rrc} ₽` : '—'} />
              <Stat label="Quantity" value={selectedProduct.quantity} />
              <Stat label="Model" value={selectedProduct.model || '—'} />
            </div>
            <div className="meta-block">
              <strong>Характеристики</strong>
              {selectedProduct.parameters?.length ? (
                <ul className="plain-list">
                  {selectedProduct.parameters.map((item, index) => (
                    <li key={`${item.name}-${index}`}>{item.name}: {item.value}</li>
                  ))}
                </ul>
              ) : (
                <p className="muted">Характеристики отсутствуют.</p>
              )}
            </div>
            <div className="actions-row">
              <button className="btn" onClick={() => addToCart(selectedProduct.id)}>Добавить в корзину</button>
            </div>
          </>
        ) : (
          <EmptyState text="Выберите товар слева, чтобы увидеть детальную карточку." />
        )}
      </Card>
    </div>
  );
}

function CartView({ api, token, setGlobalError }) {
  const [basket, setBasket] = useState(null);
  const [contacts, setContacts] = useState([]);
  const [confirmForm, setConfirmForm] = useState({ contact_id: '' });
  const [message, setMessage] = useState('');

  useEffect(() => {
    if (token) {
      loadBasket();
      loadContacts();
    }
  }, [token]);

  async function loadBasket() {
    if (!token) return;
    try {
      const data = await api.requestJson('/basket/');
      setBasket(data);
      setGlobalError('');
    } catch (error) {
      setGlobalError(formatError(error));
    }
  }

  async function loadContacts() {
    if (!token) return;
    try {
      const data = await api.requestJson('/contacts/');
      const items = extractResults(data).filter((contact) => contact.type === 'address');
      setContacts(items);
      if (!confirmForm.contact_id && items[0]) {
        setConfirmForm((prev) => ({ ...prev, contact_id: items[0].id }));
      }
    } catch (error) {
      setGlobalError(formatError(error));
    }
  }

  async function updateItem(itemId, quantity) {
    try {
      const data = await api.requestJson(`/basket/${itemId}/`, 'PATCH', { quantity: Number(quantity) });
      setBasket(data);
      setMessage('Количество обновлено.');
      setGlobalError('');
    } catch (error) {
      setGlobalError(formatError(error));
    }
  }

  async function removeItem(itemId) {
    try {
      await api.requestJson(`/basket/${itemId}/`, 'DELETE');
      setMessage('Позиция удалена.');
      await loadBasket();
      setGlobalError('');
    } catch (error) {
      setGlobalError(formatError(error));
    }
  }

  async function confirmOrder() {
    try {
      const data = await api.requestJson('/orders/confirm/', 'POST', {
        basket_id: basket?.id,
        contact_id: Number(confirmForm.contact_id),
      });
      setMessage(`Заказ №${data.id} подтверждён.`);
      await loadBasket();
      setGlobalError('');
    } catch (error) {
      setGlobalError(formatError(error));
    }
  }

  if (!token) {
    return <LockedSection text="Войдите buyer-пользователем, чтобы управлять корзиной." />;
  }

  return (
    <div className="page-grid two-columns">
      <Card title="Корзина" subtitle="Позиции текущего заказа со статусом basket.">
        <div className="list-panel">
          {basket?.items?.length ? basket.items.map((item) => (
            <BasketRow key={item.id} item={item} onUpdate={updateItem} onRemove={removeItem} />
          )) : <EmptyState text="Корзина пока пуста. Добавьте товары из каталога." />}
        </div>
        <div className="summary-row">
          <span>Basket ID: {basket?.id || '—'}</span>
          <span>Сумма: {basket?.total_sum || '0.00'} ₽</span>
        </div>
        {message ? <div className="notice success">{message}</div> : null}
      </Card>

      <Card title="Подтверждение заказа" subtitle="Для подтверждения нужен контакт типа address.">
        <Field label="Контакт доставки">
          <select value={confirmForm.contact_id} onChange={(event) => setConfirmForm({ contact_id: event.target.value })}>
            <option value="">Выберите адрес</option>
            {contacts.map((contact) => (
              <option key={contact.id} value={contact.id}>
                #{contact.id} · {contact.value?.city}, {contact.value?.street}, {contact.value?.house}
              </option>
            ))}
          </select>
        </Field>
        <div className="actions-row">
          <button className="btn" onClick={loadBasket}>Обновить корзину</button>
          <button className="btn btn-secondary" onClick={loadContacts}>Обновить адреса</button>
          <button className="btn" onClick={confirmOrder}>Подтвердить заказ</button>
        </div>
        <JsonBlock data={{ basket, addresses: contacts }} />
      </Card>
    </div>
  );
}

function ContactsView({ api, token, setGlobalError }) {
  const [contacts, setContacts] = useState([]);
  const [phoneForm, setPhoneForm] = useState({ phone: '+79990000000' });
  const [addressForm, setAddressForm] = useState({
    last_name: 'Иванов',
    first_name: 'Иван',
    middle_name: 'Иванович',
    email: 'buyer@example.com',
    phone: '+79990000000',
    address: 'Подъезд 2, этаж 4',
    city: 'Москва',
    street: 'Тверская',
    house: '1',
    building: '',
    structure: '',
    apartment: '10',
  });

  useEffect(() => {
    if (token) loadContacts();
  }, [token]);

  async function loadContacts() {
    try {
      const data = await api.requestJson('/contacts/');
      setContacts(extractResults(data));
      setGlobalError('');
    } catch (error) {
      setGlobalError(formatError(error));
    }
  }

  async function createPhone() {
    try {
      await api.requestJson('/contacts/', 'POST', { type: 'phone', ...phoneForm });
      await loadContacts();
    } catch (error) {
      setGlobalError(formatError(error));
    }
  }

  async function createAddress() {
    try {
      await api.requestJson('/contacts/', 'POST', { type: 'address', ...addressForm });
      await loadContacts();
    } catch (error) {
      setGlobalError(formatError(error));
    }
  }

  async function deleteContact(contactId) {
    try {
      await api.requestJson(`/contacts/${contactId}/`, 'DELETE');
      await loadContacts();
    } catch (error) {
      setGlobalError(formatError(error));
    }
  }

  if (!token) {
    return <LockedSection text="Войдите, чтобы управлять контактами пользователя." />;
  }

  return (
    <div className="page-grid two-columns">
      <Card title="Контакты пользователя" subtitle="Ограничения backend: 1 phone и до 5 address.">
        <div className="actions-row">
          <button className="btn" onClick={loadContacts}>Обновить список</button>
        </div>
        <div className="list-panel">
          {contacts.length ? contacts.map((contact) => (
            <div key={contact.id} className="entity-card">
              <div>
                <strong>#{contact.id} · {contact.type}</strong>
                <p className="muted">{summarizeContact(contact)}</p>
              </div>
              <button className="btn btn-danger" onClick={() => deleteContact(contact.id)}>Удалить</button>
            </div>
          )) : <EmptyState text="Контактов пока нет." />}
        </div>
      </Card>

      <Card title="Телефон и адрес доставки" subtitle="Frontend отправляет структуру строго под backend serializer.">
        <Field label="Телефон пользователя">
          <input value={phoneForm.phone} onChange={(event) => setPhoneForm({ phone: event.target.value })} />
        </Field>
        <div className="actions-row">
          <button className="btn btn-secondary" onClick={createPhone}>Добавить phone</button>
        </div>
        <hr className="separator" />
        <FormGrid>
          {Object.entries({
            last_name: 'Фамилия',
            first_name: 'Имя',
            middle_name: 'Отчество',
            email: 'Email',
            phone: 'Телефон',
            address: 'Адрес',
            city: 'Город',
            street: 'Улица',
            house: 'Дом',
            building: 'Корпус',
            structure: 'Строение',
            apartment: 'Квартира',
          }).map(([key, label]) => (
            <Field label={label} key={key}>
              <input value={addressForm[key]} onChange={(event) => setAddressForm({ ...addressForm, [key]: event.target.value })} />
            </Field>
          ))}
        </FormGrid>
        <div className="actions-row">
          <button className="btn" onClick={createAddress}>Добавить address</button>
        </div>
      </Card>
    </div>
  );
}

function OrdersView({ api, token, setGlobalError }) {
  const [orders, setOrders] = useState([]);
  const [selectedOrder, setSelectedOrder] = useState(null);

  useEffect(() => {
    if (token) loadOrders();
  }, [token]);

  async function loadOrders() {
    try {
      const data = await api.requestJson('/orders/');
      const items = extractResults(data);
      setOrders(items);
      if (items[0]) {
        await loadOrder(items[0].id);
      }
      setGlobalError('');
    } catch (error) {
      setGlobalError(formatError(error));
    }
  }

  async function loadOrder(orderId) {
    try {
      const data = await api.requestJson(`/orders/${orderId}/`);
      setSelectedOrder(data);
      setGlobalError('');
    } catch (error) {
      setGlobalError(formatError(error));
    }
  }

  if (!token) {
    return <LockedSection text="Войдите, чтобы видеть список заказов." />;
  }

  return (
    <div className="page-grid two-columns">
      <Card title="Список заказов" subtitle="Buyer видит свои, admin — все.">
        <div className="actions-row">
          <button className="btn" onClick={loadOrders}>Обновить</button>
        </div>
        <div className="list-panel">
          {orders.length ? orders.map((order) => (
            <button key={order.id} className={`list-item ${selectedOrder?.id === order.id ? 'list-item-active' : ''}`} onClick={() => loadOrder(order.id)}>
              <span className="list-item-title">Заказ #{order.id}</span>
              <span className="list-item-subtitle">{order.state} · {order.total_sum} ₽ · позиций {order.items_count}</span>
            </button>
          )) : <EmptyState text="Заказов пока нет." />}
        </div>
      </Card>
      <Card title="Детали заказа" subtitle="Контакты и позиции заказа.">
        {selectedOrder ? <JsonBlock data={selectedOrder} /> : <EmptyState text="Выберите заказ слева." />}
      </Card>
    </div>
  );
}

function ShopView({ api, token, taskId, setTaskId, setGlobalError }) {
  const [shopState, setShopState] = useState({ name: '', url: '', filename: '', state: true });
  const [shopOrders, setShopOrders] = useState([]);
  const [taskStatus, setTaskStatus] = useState(null);
  const [importFile, setImportFile] = useState(null);

  useEffect(() => {
    if (token) loadShopState();
  }, [token]);

  async function loadShopState() {
    try {
      const data = await api.requestJson('/partner/state/');
      setShopState(data);
      setGlobalError('');
    } catch (error) {
      setGlobalError(formatError(error));
    }
  }

  async function saveShopState() {
    try {
      const data = await api.requestJson('/partner/state/', 'POST', shopState);
      setShopState(data);
      setGlobalError('');
    } catch (error) {
      setGlobalError(formatError(error));
    }
  }

  async function importCatalog(mode) {
    try {
      let data;
      if (mode === 'file' && importFile) {
        const formData = new FormData();
        formData.append('file', importFile);
        data = await api.requestForm('/partner/import/', formData);
      } else if (mode === 'url') {
        data = await api.requestJson('/partner/import/', 'POST', { url: shopState.url });
      } else if (mode === 'filename') {
        data = await api.requestJson('/partner/import/', 'POST', { filename: shopState.filename });
      } else {
        data = await api.requestJson('/partner/import/', 'POST', {});
      }
      setTaskId(data.task_id || '');
      setTaskStatus(data);
      setGlobalError('');
    } catch (error) {
      setGlobalError(formatError(error));
    }
  }

  async function loadPartnerOrders() {
    try {
      const data = await api.requestJson('/partner/orders/');
      setShopOrders(extractResults(data));
      setGlobalError('');
    } catch (error) {
      setGlobalError(formatError(error));
    }
  }

  async function exportCatalog() {
    try {
      const { blob, filename } = await api.requestBlob('/partner/export/');
      downloadBlob(blob, filename);
      setGlobalError('');
    } catch (error) {
      setGlobalError(formatError(error));
    }
  }

  async function exportCatalogTask() {
    try {
      const data = await api.requestJson('/partner/export-task/', 'POST', {});
      setTaskId(data.task_id || '');
      setTaskStatus(data);
      setGlobalError('');
    } catch (error) {
      setGlobalError(formatError(error));
    }
  }

  async function loadTaskStatus() {
    if (!taskId) return;
    try {
      const data = await api.requestJson(`/tasks/${taskId}/`);
      setTaskStatus(data);
      setGlobalError('');
    } catch (error) {
      setGlobalError(formatError(error));
    }
  }

  if (!token) {
    return <LockedSection text="Войдите shop-пользователем, чтобы управлять магазином." />;
  }

  return (
    <div className="page-grid two-columns">
      <Card title="Состояние магазина" subtitle="Настройки shop-пользователя и источники импорта каталога.">
        <FormGrid>
          <Field label="Название"><input value={shopState.name || ''} onChange={(event) => setShopState({ ...shopState, name: event.target.value })} /></Field>
          <Field label="URL каталога"><input value={shopState.url || ''} onChange={(event) => setShopState({ ...shopState, url: event.target.value })} placeholder="https://example.com/catalog.yaml" /></Field>
          <Field label="Filename"><input value={shopState.filename || ''} onChange={(event) => setShopState({ ...shopState, filename: event.target.value })} placeholder="sample_data/shop1.yaml" /></Field>
          <Field label="Принимать заказы">
            <select value={shopState.state ? 'true' : 'false'} onChange={(event) => setShopState({ ...shopState, state: event.target.value === 'true' })}>
              <option value="true">Да</option>
              <option value="false">Нет</option>
            </select>
          </Field>
        </FormGrid>
        <div className="actions-row">
          <button className="btn" onClick={loadShopState}>Загрузить state</button>
          <button className="btn btn-secondary" onClick={saveShopState}>Сохранить state</button>
        </div>
        <hr className="separator" />
        <Field label="Импорт из файла">
          <input type="file" accept=".yaml,.yml" onChange={(event) => setImportFile(event.target.files?.[0] || null)} />
        </Field>
        <div className="actions-row wrap">
          <button className="btn" onClick={() => importCatalog('file')}>Импортировать file</button>
          <button className="btn btn-secondary" onClick={() => importCatalog('url')}>Импортировать по url</button>
          <button className="btn btn-secondary" onClick={() => importCatalog('filename')}>Импортировать по filename</button>
          <button className="btn btn-secondary" onClick={() => importCatalog('saved')}>Импортировать из сохранённого источника</button>
        </div>
        <hr className="separator" />
        <div className="actions-row wrap">
          <button className="btn" onClick={exportCatalog}>Скачать YAML экспорт</button>
          <button className="btn btn-secondary" onClick={exportCatalogTask}>Запустить export-task</button>
        </div>
      </Card>

      <Card title="Заказы магазина и фоновые задачи" subtitle="Shop видит только те заказы, где есть его товары.">
        <div className="actions-row wrap">
          <button className="btn" onClick={loadPartnerOrders}>Показать заказы магазина</button>
          <button className="btn btn-secondary" onClick={loadTaskStatus} disabled={!taskId}>Проверить task #{taskId || '—'}</button>
        </div>
        <div className="stack">
          <JsonBlock data={taskStatus} emptyText="Статус задачи пока не запрашивался." />
          <JsonBlock data={shopOrders} emptyText="Заказы магазина ещё не загружены." />
        </div>
      </Card>
    </div>
  );
}

function AdminView({ api, token, taskId, setTaskId, setGlobalError }) {
  const [orders, setOrders] = useState([]);
  const [selectedOrderId, setSelectedOrderId] = useState('');
  const [selectedStatus, setSelectedStatus] = useState('confirmed');
  const [taskStatus, setTaskStatus] = useState(null);

  useEffect(() => {
    if (token) loadOrders();
  }, [token]);

  async function loadOrders() {
    try {
      const data = await api.requestJson('/orders/');
      const items = extractResults(data);
      setOrders(items);
      if (!selectedOrderId && items[0]) setSelectedOrderId(String(items[0].id));
      setGlobalError('');
    } catch (error) {
      setGlobalError(formatError(error));
    }
  }

  async function updateOrderStatus() {
    try {
      const data = await api.requestJson(`/orders/${selectedOrderId}/status/`, 'PATCH', { state: selectedStatus });
      setTaskStatus(data);
      await loadOrders();
      setGlobalError('');
    } catch (error) {
      setGlobalError(formatError(error));
    }
  }

  async function loadTaskStatus() {
    try {
      const data = await api.requestJson(`/tasks/${taskId}/`);
      setTaskStatus(data);
      setGlobalError('');
    } catch (error) {
      setGlobalError(formatError(error));
    }
  }

  if (!token) {
    return <LockedSection text="Войдите администратором, чтобы менять статусы заказов и смотреть задачи." />;
  }

  return (
    <div className="page-grid two-columns">
      <Card title="Управление заказами" subtitle="Эта зона доступна только пользователю с is_staff=true.">
        <FormGrid>
          <Field label="Order">
            <select value={selectedOrderId} onChange={(event) => setSelectedOrderId(event.target.value)}>
              <option value="">Выберите заказ</option>
              {orders.map((order) => (
                <option key={order.id} value={order.id}>#{order.id} · {order.state} · {order.total_sum} ₽</option>
              ))}
            </select>
          </Field>
          <Field label="Новый статус">
            <select value={selectedStatus} onChange={(event) => setSelectedStatus(event.target.value)}>
              {['new', 'confirmed', 'assembled', 'sent', 'delivered', 'canceled'].map((status) => (
                <option key={status} value={status}>{status}</option>
              ))}
            </select>
          </Field>
        </FormGrid>
        <div className="actions-row wrap">
          <button className="btn" onClick={loadOrders}>Обновить список заказов</button>
          <button className="btn btn-secondary" onClick={updateOrderStatus} disabled={!selectedOrderId}>Применить статус</button>
        </div>
        <JsonBlock data={orders} emptyText="Список заказов будет показан здесь." />
      </Card>

      <Card title="Статус Celery-задач" subtitle="Укажите task id из импорта или экспорта каталога.">
        <Field label="Task ID">
          <input value={taskId} onChange={(event) => setTaskId(event.target.value)} placeholder="UUID задачи Celery" />
        </Field>
        <div className="actions-row">
          <button className="btn" onClick={loadTaskStatus} disabled={!taskId}>Проверить задачу</button>
        </div>
        <JsonBlock data={taskStatus} emptyText="Результат запроса статуса появится здесь." />
      </Card>
    </div>
  );
}

function Card({ title, subtitle, children }) {
  return (
    <section className="card">
      <div className="card-header">
        <div>
          <h3>{title}</h3>
          {subtitle ? <p className="muted">{subtitle}</p> : null}
        </div>
      </div>
      {children}
    </section>
  );
}

function FormGrid({ children }) {
  return <div className="form-grid">{children}</div>;
}

function Field({ label, children }) {
  return (
    <label className="field">
      <span className="field-label">{label}</span>
      {children}
    </label>
  );
}

function Stat({ label, value }) {
  return (
    <div className="stat-card">
      <span className="stat-label">{label}</span>
      <strong>{value}</strong>
    </div>
  );
}

function JsonBlock({ data, emptyText = 'Нет данных.' }) {
  if (!data || (Array.isArray(data) && !data.length)) {
    return <EmptyState text={emptyText} />;
  }
  return <pre className="json-block">{JSON.stringify(data, null, 2)}</pre>;
}

function EmptyState({ text }) {
  return <div className="empty-state">{text}</div>;
}

function LockedSection({ text }) {
  return (
    <div className="card">
      <EmptyState text={text} />
    </div>
  );
}

function BasketRow({ item, onUpdate, onRemove }) {
  const [quantity, setQuantity] = useState(item.quantity);
  return (
    <div className="entity-card">
      <div>
        <strong>{item.product_name}</strong>
        <p className="muted">{item.shop} · {item.price} ₽ · model {item.model || '—'} · line total {item.line_total} ₽</p>
      </div>
      <div className="entity-actions">
        <input className="small-input" type="number" min="1" value={quantity} onChange={(event) => setQuantity(event.target.value)} />
        <button className="btn btn-secondary" onClick={() => onUpdate(item.id, quantity)}>Обновить</button>
        <button className="btn btn-danger" onClick={() => onRemove(item.id)}>Удалить</button>
      </div>
    </div>
  );
}

function formatError(error) {
  if (!error) return 'Неизвестная ошибка.';
  if (error.data) {
    if (typeof error.data === 'string') return error.data;
    return JSON.stringify(error.data, null, 2);
  }
  return error.message || 'Неизвестная ошибка.';
}

function summarizeContact(contact) {
  if (contact.type === 'phone') return contact.value?.phone || 'Телефон не указан';
  return `${contact.value?.last_name || ''} ${contact.value?.first_name || ''}, ${contact.value?.city || ''}, ${contact.value?.street || ''}, ${contact.value?.house || ''}`.trim();
}

function downloadBlob(blob, filename) {
  const url = URL.createObjectURL(blob);
  const link = document.createElement('a');
  link.href = url;
  link.download = filename || 'export.yaml';
  document.body.appendChild(link);
  link.click();
  link.remove();
  URL.revokeObjectURL(url);
}

export default App;
