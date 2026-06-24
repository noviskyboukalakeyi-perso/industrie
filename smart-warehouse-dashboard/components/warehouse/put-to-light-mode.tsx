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
  getRotationClassLabel, 
  getRotationClassColor,
  getRotationClassFromCase,
  formatPrice,
  activateLed,
  type Product 
} from "@/lib/warehouse-data"
import { 
  Package, 
  Tag, 
  DollarSign,
  MapPin,
  Lightbulb,
  BarChart3,
  Laptop,
  Smartphone,
  Watch,
  ImageIcon
} from "lucide-react"

interface PutToLightModeProps {
  scannedProductId: string
}

export function PutToLightMode({ scannedProductId }: PutToLightModeProps) {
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

  // Update product and trigger wireless LED (Put-to-Light: Solid Blue) when selection changes
  useEffect(() => {
    if (selectedProductId && products.length > 0) {
      const product = products.find((p) => p.product_id === selectedProductId)
      setCurrentProduct(product || null)
      
      activateLed(selectedProductId, 'put')
        .then((res) => console.log("ESP32 Put LED activated:", res))
        .catch((err) => console.error("Error activating put LED:", err))
    } else if (!selectedProductId) {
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
          Select Product for Storage
        </label>
        <Select value={selectedProductId || ""} onValueChange={setSelectedProductId}>
          <SelectTrigger className="bg-input border-border">
            <SelectValue placeholder="Choose a product to store..." />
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
          <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
            {/* Left Column - Product Image */}
            <Card className="bg-card border-border">
              <CardHeader className="pb-3">
                <CardTitle className="flex items-center gap-2 text-card-foreground">
                  <ImageIcon className="h-5 w-5 text-neon-blue" />
                  Product Visual
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  <div className="aspect-square max-w-xs mx-auto bg-secondary/30 rounded-xl overflow-hidden border border-border">
                    <img
                      src={currentProduct.image_url ?? ''}
                      alt={currentProduct.name}
                      className="w-full h-full object-cover"
                    />
                  </div>
                  <div className="text-center">
                    <p className="text-lg font-semibold text-card-foreground">
                      {currentProduct.name}
                    </p>
                    <p className="text-muted-foreground">{currentProduct.brand}</p>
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

            {/* Center Column - Product Info */}
            <Card className="bg-card border-border">
              <CardHeader className="pb-3">
                <CardTitle className="flex items-center gap-2 text-card-foreground">
                  <Package className="h-5 w-5 text-neon-blue" />
                  Product Information
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                {/* Product Name & Brand */}
                <div className="space-y-1">
                  <div className="flex items-center gap-2 text-muted-foreground text-sm">
                    <Tag className="h-4 w-4" />
                    Item Details
                  </div>
                  <p className="text-xl font-semibold text-card-foreground">{currentProduct.name}</p>
                  <p className="text-muted-foreground">{currentProduct.brand}</p>
                </div>

                {/* Price */}
                <div className="space-y-1">
                  <div className="flex items-center gap-2 text-muted-foreground text-sm">
                    <DollarSign className="h-4 w-4" />
                    Purchase Price
                  </div>
                  <p className="text-2xl font-bold text-neon-green">
                    {formatPrice(currentProduct.selling_price)}
                  </p>
                </div>

                {/* Type Badge */}
                <div className="flex items-center gap-2">
                  {getTypeIcon(currentProduct.type)}
                  <Badge variant="outline" className="capitalize border-border">
                    {currentProduct.type}
                  </Badge>
                </div>

                {/* Rotation Class */}
                <div className="space-y-2">
                  <div className="flex items-center gap-2 text-muted-foreground text-sm">
                    <BarChart3 className="h-4 w-4" />
                    Logistics Rotation
                  </div>
                  <Badge className={`${getRotationClassColor(getRotationClassFromCase(currentProduct.case_id))} px-3 py-1`}>
                    Class {getRotationClassFromCase(currentProduct.case_id)} - {getRotationClassLabel(getRotationClassFromCase(currentProduct.case_id))}
                  </Badge>
                  <p className="text-xs text-muted-foreground">
                    Monthly Sales Volume: {currentProduct.num_ratings ?? currentProduct.num_reviews ?? 0} units
                  </p>
                </div>
              </CardContent>
            </Card>

            {/* Right Column - Storage Target */}
            <Card className="bg-card border-border border-2 border-neon-blue/50">
              <CardHeader className="pb-3">
                <CardTitle className="flex items-center gap-2 text-card-foreground">
                  <MapPin className="h-5 w-5 text-neon-blue" />
                  Storage Target
                </CardTitle>
              </CardHeader>
              <CardContent className="flex flex-col items-center justify-center py-8">
                <div className="text-center space-y-4">
                  <div className="inline-flex items-center justify-center w-32 h-32 rounded-2xl bg-neon-blue/20 border-4 border-neon-blue shadow-[0_0_30px_rgba(59,130,246,0.5)]">
                    <span className="text-6xl font-bold text-neon-blue font-mono">
                      {currentProduct.case_id}
                    </span>
                  </div>
                  <div>
                    <p className="text-lg font-medium text-card-foreground">Case de stockage cible</p>
                    <p className="text-sm text-muted-foreground">
                      Placez le produit à cet emplacement
                    </p>
                  </div>
                  
                  {/* LED Indicator */}
                  <div className="flex items-center justify-center gap-2 mt-4">
                    <span className="h-3 w-3 rounded-full bg-neon-blue animate-pulse-glow" style={{ color: 'rgb(59, 130, 246)' }} />
                    <span className="text-sm text-neon-blue font-medium">LED Bleue Active (Wi-Fi)</span>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Wireless Command Alert */}
          <Card className="bg-neon-blue/10 border-neon-blue/30 border-2">
            <CardContent className="py-4">
              <div className="flex items-center gap-3">
                <Lightbulb className="h-6 w-6 text-neon-blue animate-pulse" />
                <div>
                  <p className="font-medium text-neon-blue">
                    [COMMANDE WI-FI] LED bleue allumée sur la case {currentProduct.case_id} pour guider le rangement.
                  </p>
                  <p className="text-sm text-muted-foreground mt-1">
                    Requête HTTP envoyée à l'ESP32 : GET http://192.168.1.50/allumer?case={currentProduct.case_id}&color=blue&action=on
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>
        </>
      ) : (
        <Card className="bg-card border-border border-dashed">
          <CardContent className="py-16 text-center">
            <Package className="h-12 w-12 text-muted-foreground mx-auto mb-4" />
            <p className="text-muted-foreground">
              Select a product or scan a QR code to begin storage operation
            </p>
          </CardContent>
        </Card>
      )}
    </div>
  )
}
