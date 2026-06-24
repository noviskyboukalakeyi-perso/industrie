export interface Product {
  product_id: string
  name: string
  brand?: string | null
  type: "laptop" | "phone" | "watch"
  selling_price?: number | null
  mrp?: number | null
  discount?: string | null
  ratings?: number | null
  num_ratings?: number | null
  num_reviews?: number | null
  details?: string | null
  image_url?: string | null
  case_id?: string | null
}

const API_BASE = process.env.NEXT_PUBLIC_API_BASE ?? 'http://127.0.0.1:8000'

function handleFetchResponse(response: Response) {
  if (!response.ok) {
    throw new Error(`API error ${response.status}: ${response.statusText}`)
  }
  return response.json()
}

export async function fetchProducts(): Promise<Product[]> {
  const response = await fetch(`${API_BASE}/products`, { cache: 'no-store' })
  return handleFetchResponse(response)
}

export async function fetchProductById(productId: string): Promise<Product | null> {
  const response = await fetch(`${API_BASE}/products/${productId}`, { cache: 'no-store' })
  if (response.status === 404) {
    return null
  }
  return handleFetchResponse(response)
}

export async function fetchCases(): Promise<{ case_id: string; row_letter: string; column_num: number; is_occupied: boolean }[]> {
  const response = await fetch(`${API_BASE}/cases`, { cache: 'no-store' })
  return handleFetchResponse(response)
}

export async function assignProduct(productId: string, caseId: string): Promise<Product> {
  const response = await fetch(`${API_BASE}/assign`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ product_id: productId, case_id: caseId }),
  })
  return handleFetchResponse(response)
}

export interface HardwareStatus {
  controller: string
  connection: string
  ip_address: string
  status: string
  mock_mode: boolean
}

export async function fetchHardwareStatus(): Promise<HardwareStatus> {
  const response = await fetch(`${API_BASE}/hardware/status`, { cache: 'no-store' })
  return handleFetchResponse(response)
}

export async function activateLed(productId: string, mode: 'put' | 'pick'): Promise<{ status: string; case_id: string; color: string; action: string; esp32_ip: string; mock: boolean }> {
  const response = await fetch(`${API_BASE}/products/${productId}/activate?mode=${mode}`, {
    method: 'POST'
  })
  return handleFetchResponse(response)
}

export interface SystemConfig {
  esp32_ip: string
  mock_esp32: boolean
}

export async function fetchSystemConfig(): Promise<SystemConfig> {
  const response = await fetch(`${API_BASE}/config`, { cache: 'no-store' })
  return handleFetchResponse(response)
}

export async function updateSystemConfig(config: SystemConfig): Promise<any> {
  const response = await fetch(`${API_BASE}/config`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(config)
  })
  return handleFetchResponse(response)
}

export function getRotationClassLabel(rotationClass: "A" | "B" | "C" | undefined): string {
  switch (rotationClass) {
    case "A": return "Top vendus"
    case "B": return "Moyenne"
    case "C": return "Moins vendus"
    default: return "Inconnue"
  }
}

export function getRotationClassColor(rotationClass: "A" | "B" | "C" | undefined): string {
  switch (rotationClass) {
    case "A": return "bg-neon-green text-accent-foreground"
    case "B": return "bg-neon-blue text-primary-foreground"
    case "C": return "bg-secondary text-secondary-foreground"
    default: return "bg-muted text-muted-foreground"
  }
}

export function getRotationClassFromCase(caseId?: string | null): "A" | "B" | "C" | undefined {
  if (!caseId || caseId.length < 2) {
    return undefined
  }
  const row = caseId[0].toUpperCase()
  if (row === 'A') return 'A'
  if (row === 'B') return 'B'
  if (row === 'C') return 'C'
  return undefined
}

export function formatPrice(price?: number | null): string {
  if (price == null) {
    return "N/A"
  }
  return new Intl.NumberFormat("en-IN", {
    style: "currency",
    currency: "INR",
    maximumFractionDigits: 0
  }).format(price)
}
