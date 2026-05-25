"use client"

import { useState } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Badge } from "@/components/ui/badge"
import { Separator } from "@/components/ui/separator"
import { 
  Factory, 
  Database, 
  Cpu, 
  QrCode,
  Wifi,
  Usb
} from "lucide-react"

interface SidebarProps {
  onQrScan: (productId: string) => void
  scannedProductId: string
}

export function Sidebar({ onQrScan, scannedProductId }: SidebarProps) {
  const [inputValue, setInputValue] = useState("")

  const handleScan = (e: React.FormEvent) => {
    e.preventDefault()
    if (inputValue.trim()) {
      onQrScan(inputValue.trim())
    }
  }

  return (
    <aside className="w-80 bg-sidebar border-r border-sidebar-border flex flex-col h-full">
      {/* Header */}
      <div className="p-4 border-b border-sidebar-border">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-neon-blue/20 text-neon-blue">
            <Factory className="h-6 w-6" />
          </div>
          <div>
            <h1 className="font-semibold text-sidebar-foreground text-sm">
              Smart Warehouse UI v1.0
            </h1>
            <p className="text-xs text-muted-foreground">Flipkart Edition</p>
          </div>
        </div>
      </div>

      {/* Hardware Status */}
      <div className="p-4 space-y-3">
        <h2 className="text-xs font-medium text-muted-foreground uppercase tracking-wider">
          Hardware Status
        </h2>
        
        {/* Database Status */}
        <Card className="bg-sidebar-accent border-sidebar-border">
          <CardContent className="p-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Database className="h-4 w-4 text-muted-foreground" />
                <span className="text-sm font-medium text-sidebar-foreground">Database</span>
              </div>
              <Badge variant="outline" className="bg-neon-green/10 text-neon-green border-neon-green/30 text-xs">
                <span className="mr-1.5 h-1.5 w-1.5 rounded-full bg-neon-green inline-block animate-pulse" />
                Connected
              </Badge>
            </div>
            <div className="mt-2 flex items-center gap-2 text-xs text-muted-foreground">
              <Wifi className="h-3 w-3" />
              <span>FastAPI Backend Active</span>
            </div>
          </CardContent>
        </Card>

        {/* Arduino Controller */}
        <Card className="bg-sidebar-accent border-sidebar-border">
          <CardContent className="p-3">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-2">
                <Cpu className="h-4 w-4 text-muted-foreground" />
                <span className="text-sm font-medium text-sidebar-foreground">Arduino Controller</span>
              </div>
              <Badge variant="outline" className="bg-neon-green/10 text-neon-green border-neon-green/30 text-xs">
                <span className="mr-1.5 h-1.5 w-1.5 rounded-full bg-neon-green inline-block animate-pulse" />
                Active
              </Badge>
            </div>
            <div className="mt-2 flex items-center gap-2 text-xs text-muted-foreground">
              <Usb className="h-3 w-3" />
              <span>USB COM3 Port</span>
            </div>
          </CardContent>
        </Card>
      </div>

      <Separator className="bg-sidebar-border" />

      {/* QR Code Scanner */}
      <div className="p-4 flex-1">
        <h2 className="text-xs font-medium text-muted-foreground uppercase tracking-wider mb-3">
          QR Code Scan Simulation
        </h2>
        
        <Card className="bg-sidebar-accent border-sidebar-border">
          <CardHeader className="pb-2 pt-3 px-3">
            <CardTitle className="text-sm flex items-center gap-2 text-sidebar-foreground">
              <QrCode className="h-4 w-4 text-neon-blue" />
              Simulate QR Scan
            </CardTitle>
          </CardHeader>
          <CardContent className="px-3 pb-3">
            <form onSubmit={handleScan} className="space-y-3">
              <div className="space-y-1.5">
                <Label htmlFor="product-id" className="text-xs text-muted-foreground">
                  Product ID
                </Label>
                <Input
                  id="product-id"
                  placeholder="laptop_001"
                  value={inputValue}
                  onChange={(e) => setInputValue(e.target.value)}
                  className="bg-input border-border text-sm h-9"
                />
              </div>
              <button
                type="submit"
                className="w-full h-9 bg-neon-blue text-primary-foreground text-sm font-medium rounded-md hover:bg-neon-blue/90 transition-colors"
              >
                Scan Product
              </button>
            </form>

            {scannedProductId && (
              <div className="mt-3 p-2 bg-neon-green/10 border border-neon-green/30 rounded-md">
                <p className="text-xs text-neon-green font-mono">
                  Last Scanned: {scannedProductId}
                </p>
              </div>
            )}
          </CardContent>
        </Card>
      </div>

      {/* Footer */}
      <div className="p-4 border-t border-sidebar-border">
        <div className="flex items-center justify-between text-xs text-muted-foreground">
          <span>System Status</span>
          <div className="flex items-center gap-1.5">
            <span className="h-2 w-2 rounded-full bg-neon-green animate-pulse" />
            <span className="text-neon-green">All Systems Operational</span>
          </div>
        </div>
      </div>
    </aside>
  )
}
