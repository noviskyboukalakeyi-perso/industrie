"use client"

import { useState, useEffect } from "react"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Badge } from "@/components/ui/badge"
import { Separator } from "@/components/ui/separator"
import { 
  fetchHardwareStatus, 
  type HardwareStatus 
} from "@/lib/warehouse-data"
import { 
  Factory, 
  Database, 
  Cpu, 
  QrCode,
  Wifi,
  Camera,
  CameraOff
} from "lucide-react"

interface SidebarProps {
  onQrScan: (productId: string) => void
  scannedProductId: string
}

export function Sidebar({ onQrScan, scannedProductId }: SidebarProps) {
  const [inputValue, setInputValue] = useState("")
  const [hwStatus, setHwStatus] = useState<HardwareStatus | null>(null)
  const [cameraActive, setCameraActive] = useState(false)

  useEffect(() => {
    let scanner: any = null
    if (cameraActive) {
      import("html5-qrcode")
        .then((module) => {
          scanner = new module.Html5QrcodeScanner(
            "qr-reader",
            {
              fps: 10,
              qrbox: { width: 180, height: 180 },
              aspectRatio: 1.0,
            },
            /* verbose= */ false
          )

          scanner.render(
            (decodedText: string) => {
              onQrScan(decodedText)
              setCameraActive(false)
              scanner.clear().catch((err: any) => console.error("Error clearing scanner:", err))
            },
            (error: any) => {
              // Ignore scanning errors as it runs continuously
            }
          )
        })
        .catch((err) => {
          console.error("Failed to load html5-qrcode dynamically", err)
        })
    }

    return () => {
      if (scanner) {
        scanner.clear().catch((err: any) => console.error("Error clearing scanner on unmount:", err))
      }
    }
  }, [cameraActive, onQrScan])

  useEffect(() => {
    const getStatus = () => {
      fetchHardwareStatus()
        .then(setHwStatus)
        .catch((err) => console.error("Error fetching hardware status:", err))
    }

    getStatus()
    // Poll status every 10 seconds
    const timer = setInterval(getStatus, 10000)
    return () => clearInterval(timer)
  }, [])

  const handleScan = (e: React.FormEvent) => {
    e.preventDefault()
    if (inputValue.trim()) {
      onQrScan(inputValue.trim())
    }
  }

  return (
    <aside className="w-80 bg-sidebar border-r border-sidebar-border flex flex-col h-full">
      {/* Header (Fixed) */}
      <div className="p-4 border-b border-sidebar-border flex-shrink-0">
        <div className="flex items-center gap-3">
          <div className="p-2 rounded-lg bg-neon-blue/20 text-neon-blue">
            <Factory className="h-6 w-6" />
          </div>
          <div>
            <h1 className="font-semibold text-sidebar-foreground text-sm">
              Smart Warehouse UI v2.0
            </h1>
            <p className="text-xs text-muted-foreground">ESP32 & NoSQL Edition</p>
          </div>
        </div>
      </div>

      {/* Scrollable Container for main contents */}
      <div className="flex-1 overflow-y-auto min-h-0 py-4 space-y-4">
        {/* Hardware Status */}
        <div className="px-4 space-y-3">
          <h2 className="text-xs font-medium text-muted-foreground uppercase tracking-wider">
            Hardware Status
          </h2>
          
          {/* Database Status */}
          <Card className="bg-sidebar-accent border-sidebar-border">
            <CardContent className="p-3">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <Database className="h-4 w-4 text-muted-foreground" />
                  <span className="text-sm font-medium text-sidebar-foreground">MongoDB NoSQL</span>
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

          {/* ESP32 Controller */}
          <Card className="bg-sidebar-accent border-sidebar-border">
            <CardContent className="p-3">
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <Cpu className="h-4 w-4 text-muted-foreground" />
                  <span className="text-sm font-medium text-sidebar-foreground">
                    {hwStatus?.controller || "ESP32 Controller"}
                  </span>
                </div>
                {hwStatus?.mock_mode ? (
                  <Badge variant="outline" className="bg-amber-500/10 text-amber-500 border-amber-500/30 text-xs">
                    <span className="mr-1.5 h-1.5 w-1.5 rounded-full bg-amber-500 inline-block animate-pulse" />
                    Simulation
                  </Badge>
                ) : (
                  <Badge variant="outline" className="bg-neon-green/10 text-neon-green border-neon-green/30 text-xs">
                    <span className="mr-1.5 h-1.5 w-1.5 rounded-full bg-neon-green inline-block" />
                    Active
                  </Badge>
                )}
              </div>
              <div className="mt-2 flex items-center gap-2 text-xs text-muted-foreground">
                <Wifi className="h-3 w-3" />
                <span>Wi-Fi IP: {hwStatus?.ip_address || "192.168.1.50"}</span>
              </div>
            </CardContent>
          </Card>
        </div>

        <Separator className="bg-sidebar-border" />

        {/* QR Code Scanner */}
        <div className="px-4">
          <h2 className="text-xs font-medium text-muted-foreground uppercase tracking-wider mb-3">
            QR Code Scan Simulation
          </h2>
          
          <Card className="bg-sidebar-accent border-sidebar-border">
            <CardContent className="p-3 space-y-4">
              <div className="pb-1 border-b border-sidebar-border/30">
                <CardTitle className="text-sm flex items-center gap-2 text-sidebar-foreground">
                  <QrCode className="h-4 w-4 text-neon-blue" />
                  Simulate / Camera Scan
                </CardTitle>
              </div>

              <form onSubmit={handleScan} className="space-y-3">
                <div className="space-y-1.5">
                  <Label htmlFor="product-id" className="text-xs text-muted-foreground">
                    Product ID (e.g. laptop_001)
                  </Label>
                  <Input
                    id="product-id"
                    placeholder="laptop_001"
                    value={inputValue}
                    onChange={(e) => setInputValue(e.target.value)}
                    className="bg-input border-border text-sm h-9"
                  />
                </div>
                <div className="flex gap-2">
                  <button
                    type="submit"
                    className="flex-1 h-9 bg-neon-blue text-primary-foreground text-sm font-medium rounded-md hover:bg-neon-blue/90 transition-colors cursor-pointer"
                  >
                    Scan Product
                  </button>
                  <button
                    type="button"
                    onClick={() => setCameraActive(!cameraActive)}
                    className={`flex items-center justify-center w-9 h-9 border border-border rounded-md transition-colors cursor-pointer ${cameraActive ? 'bg-destructive/20 text-destructive border-destructive/40' : 'bg-secondary/40 text-muted-foreground hover:bg-secondary/60'}`}
                    title={cameraActive ? "Désactiver la caméra" : "Démarrer la caméra"}
                  >
                    {cameraActive ? <CameraOff className="h-4 w-4" /> : <Camera className="h-4 w-4" />}
                  </button>
                </div>
              </form>

              {/* Quick Simulation Shortcuts */}
              <div className="space-y-2 pt-2 border-t border-sidebar-border/30">
                <Label className="text-[11px] font-semibold text-muted-foreground">
                  Simulate Scan (Click Shortcut):
                </Label>
                <div className="flex flex-wrap gap-1.5">
                  {['laptop_001', 'phone_005', 'watch_010'].map((id) => (
                    <button
                      key={id}
                      type="button"
                      onClick={() => {
                        setInputValue(id)
                        onQrScan(id)
                      }}
                      className="text-[10px] font-mono px-2 py-1 rounded bg-secondary/40 text-muted-foreground hover:bg-neon-blue/20 hover:text-neon-blue hover:border-neon-blue/40 transition-all cursor-pointer border border-border"
                    >
                      {id}
                    </button>
                  ))}
                </div>
              </div>

              {cameraActive && (
                <div className="space-y-2 mt-3 pt-3 border-t border-sidebar-border/30">
                  <div id="qr-reader" className="w-full bg-black rounded-lg overflow-hidden border border-border" />
                  <p className="text-[10px] text-muted-foreground text-center leading-normal">
                    Select a product from the list to display its QR Code on your screen, snap/display it on your phone, then show it to this webcam.
                  </p>
                </div>
              )}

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
      </div>

      {/* Footer (Fixed) */}
      <div className="p-4 border-t border-sidebar-border flex-shrink-0">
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
