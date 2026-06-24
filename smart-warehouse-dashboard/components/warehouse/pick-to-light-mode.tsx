"use client"

import { useState, useEffect } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Badge } from "@/components/ui/badge"
import { 
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select"
import { 
  fetchProducts,
  formatPrice,
  activateLed,
  type Product 
} from "@/lib/warehouse-data"
import { 
  PackageOpen, 
  Camera,
  Lightbulb,
  MapPin,
  AlertTriangle,
  Laptop,
  Smartphone,
  Watch
} from "lucide-react"

interface PickToLightModeProps {
  scannedProductId: string
}

export function PickToLightMode({ scannedProductId }: PickToLightModeProps) {
  const [selectedProductId, setSelectedProductId] = useState<string>("")
  const [currentProduct, setCurrentProduct] = useState<Product | null>(null)
  const [products, setProducts] = useState<Product[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)

  // Update selection when QR is scanned
  useEffect(() => {
    if (scannedProductId) {
      setSelectedProductId(scannedProductId)
    }
  }, [scannedProductId])

  // Update product when selection changes
  useEffect(() => {
    if (selectedProductId) {
      const product = products.find((p) => p.product_id === selectedProductId)
      setCurrentProduct(product || null)
      
      // Trigger wireless LED activation (Pick mode: White LED flashing)
      activateLed(selectedProductId, 'pick')
        .then((res) => console.log("ESP32 Pick LED activated:", res))
        .catch((err) => console.error("Error activating pick LED:", err))
    } else {
      setCurrentProduct(null)
    }
  }, [selectedProductId, products])

  useEffect(() => {
    setLoading(true)
    setError(null)
    fetchProducts()
      .then((fetched) => setProducts(fetched))
      .catch((err) => setError(err.message || 'Erreur API'))
      .finally(() => setLoading(false))
  }, [])

  const getTypeIcon = (type: Product["type"]) => {
    switch (type) {
      case "laptop": return <Laptop className="h-4 w-4" />
      case "phone": return <Smartphone className="h-4 w-4" />
      case "watch": return <Watch className="h-4 w-4" />
    }
  }

  return (
    <div className="space-y-6">
      {/* Product Selector */}
      <div className="max-w-md">
        <label className="text-sm font-medium text-foreground mb-2 block">
          Select Product for Order Preparation
        </label>
        <Select value={selectedProductId || ""} onValueChange={setSelectedProductId}>
          <SelectTrigger className="bg-input border-border">
            <SelectValue placeholder="Choose a product to retrieve..." />
          </SelectTrigger>
          <SelectContent className="bg-popover border-border">
            {products.map((product) => (
              <SelectItem key={product.product_id} value={product.product_id}>
                <div className="flex items-center gap-2">
                  {getTypeIcon(product.type)}
                  <span>{product.name}</span>
                  <span className="text-muted-foreground">({product.brand})</span>
                </div>
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
        {loading && <p className="text-sm text-muted-foreground mt-2">Chargement des produits...</p>}
        {error && <p className="text-sm text-destructive mt-2">{error}</p>}
      </div>

      {currentProduct ? (
        <>
          {/* Main Content Grid */}
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Left Column - Visual Reference */}
            <Card className="bg-card border-border">
              <CardHeader className="pb-3">
                <CardTitle className="flex items-center gap-2 text-card-foreground">
                  <Camera className="h-5 w-5 text-neon-amber" />
                  Repère Visuel Numérique
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {/* Product Image */}
                  <div className="aspect-square max-w-xs mx-auto bg-secondary/30 rounded-xl overflow-hidden border border-border">
                    <img
                      src={currentProduct.image_url ?? ''}
                      alt={currentProduct.name}
                      className="w-full h-full object-cover"
                    />
                  </div>

                  {/* Product Details */}
                  <div className="text-center space-y-2">
                    <p className="text-lg font-semibold text-card-foreground">
                      {currentProduct.name}
                    </p>
                    <p className="text-muted-foreground">{currentProduct.brand}</p>
                    <Badge variant="outline" className="border-border">
                      {formatPrice(currentProduct.selling_price)}
                    </Badge>
                  </div>

                  {/* Product QR Code for Testing */}
                  <div className="flex flex-col items-center justify-center p-3 bg-secondary/20 rounded-lg border border-border max-w-[180px] mx-auto mt-4">
                    <p className="text-[11px] font-semibold text-muted-foreground mb-2 text-center">QR Code de Test (Scan)</p>
                    <div className="bg-white p-1.5 rounded-lg">
                      <img
                        src={`https://api.qrserver.com/v1/create-qr-code/?size=150x150&data=${currentProduct.product_id}`}
                        alt={`QR Code for ${currentProduct.name}`}
                        className="w-28 h-28"
                      />
                    </div>
                    <p className="text-[10px] text-muted-foreground mt-2 font-mono truncate w-full text-center">{currentProduct.product_id}</p>
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Right Column - Physical Beacon */}
            <Card className="bg-card border-border border-2 border-neon-amber/50">
              <CardHeader className="pb-3">
                <CardTitle className="flex items-center gap-2 text-card-foreground">
                  <Lightbulb className="h-5 w-5 text-neon-amber" />
                  Repère Lumineux Physique
                </CardTitle>
              </CardHeader>
              <CardContent className="flex flex-col items-center justify-center py-8">
                <div className="text-center space-y-4">
                  {/* Location Display */}
                  <div className="relative">
                    <div className="inline-flex items-center justify-center w-36 h-36 rounded-2xl bg-neon-amber/20 border-4 border-neon-amber shadow-[0_0_40px_rgba(245,158,11,0.4)]">
                      <span className="text-5xl font-bold text-neon-amber font-mono">
                        {currentProduct.case_id}
                      </span>
                    </div>
                    
                    {/* Blinking LED Indicator */}
                    <div className="absolute -top-2 -right-2">
                      <span className="flex h-5 w-5">
                        <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-white opacity-75"></span>
                        <span className="relative inline-flex rounded-full h-5 w-5 bg-white shadow-[0_0_15px_rgba(255,255,255,0.8)]"></span>
                      </span>
                    </div>
                  </div>
                  
                  <div className="flex items-center justify-center gap-2">
                    <MapPin className="h-5 w-5 text-neon-amber" />
                    <span className="text-xl font-bold text-card-foreground">
                      LOCATION: {currentProduct.case_id}
                    </span>
                    {/* Animated blinking dot */}
                    <span className="h-3 w-3 rounded-full bg-white animate-blink shadow-[0_0_10px_rgba(255,255,255,0.8)]" />
                  </div>
                  
                  <p className="text-sm text-muted-foreground">
                    Suivez la LED blanche clignotante sur l'étagère
                  </p>

                  {/* LED Status */}
                  <div className="flex items-center justify-center gap-2 pt-2">
                    <span className="h-3 w-3 rounded-full bg-white animate-pulse shadow-[0_0_10px_rgba(255,255,255,0.8)]" />
                    <span className="text-sm text-neon-white font-medium">LED Blanche Clignotante (Wi-Fi)</span>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Wireless Command Alert */}
          <Card className="bg-neon-amber/10 border-neon-amber/30 border-2">
            <CardContent className="py-4">
              <div className="flex items-center gap-3">
                <AlertTriangle className="h-6 w-6 text-neon-amber animate-pulse" />
                <div>
                  <p className="font-medium text-neon-amber">
                    [COMMANDE WI-FI] LED blanche clignotante activée sur la case {currentProduct.case_id}.
                  </p>
                  <p className="text-sm text-muted-foreground mt-1">
                    Requête HTTP envoyée à l'ESP32 : GET http://192.168.1.50/allumer?case={currentProduct.case_id}&color=white&action=blink
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>
        </>
      ) : (
        <Card className="bg-card border-border border-dashed">
          <CardContent className="py-16 text-center">
            <PackageOpen className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
            <p className="text-muted-foreground">
              Select a product or scan a QR code to begin retrieval operation
            </p>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
