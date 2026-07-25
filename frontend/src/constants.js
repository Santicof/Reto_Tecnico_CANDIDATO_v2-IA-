export const SEV_ICON  = { CRITICAL: '🔴', HIGH: '🟠', MEDIUM: '🟡', LOW: '🟢' }
export const GATE_ICON = { BLOCK: '🚫', WARN: '⚠️', APPROVE: '✅' }

export const FILES = [
  { path: 'mini_ecommerce/cart.py',     label: 'cart.py',     desc: 'Validación de qty y precios — Gate: BLOCK' },
  { path: 'mini_ecommerce/auth.py',     label: 'auth.py',     desc: 'SQL injection, secret hardcodeado — Gate: BLOCK' },
  { path: 'mini_ecommerce/checkout.py', label: 'checkout.py', desc: 'Descuento doble, carrito vacío — Gate: BLOCK' },
  { path: 'mini_ecommerce/utils.py',    label: 'utils.py',    desc: 'Bugs menores de formato — Gate: WARN' },
]
