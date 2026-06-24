"use client"

import { useState } from "react"
import { Sidebar } from "@/components/warehouse/sidebar"
import { PutToLightMode } from "@/components/warehouse/put-to-light-mode"
import { PickToLightMode } from "@/components/warehouse/pick-to-light-mode"
import { ConfigPanel } from "@/components/warehouse/config-panel"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Package, PackageOpen, Settings } from "lucide-react"

export default function WarehouseDashboard() {
  const [scannedProductId, setScannedProductId] = useState<string>("")

  return (
    <div className="flex h-screen overflow-hidden">
      {/* Sidebar */}
      <Sidebar onQrScan={setScannedProductId} scannedProductId={scannedProductId} />

      {/* Main Content */}
      <main className="flex-1 overflow-auto p-6">
        <Tabs defaultValue="pick" className="h-full flex flex-col">
          <TabsList className="grid w-full max-w-2xl grid-cols-3 bg-secondary/50 border border-border">
            <TabsTrigger
              value="pick"
              className="data-[state=active]:bg-neon-amber data-[state=active]:text-destructive-foreground gap-2"
            >
              <PackageOpen className="h-4 w-4" />
              Mode Récupération (Pick)
            </TabsTrigger>
            <TabsTrigger
              value="put"
              className="data-[state=active]:bg-neon-blue data-[state=active]:text-primary-foreground gap-2"
            >
              <Package className="h-4 w-4" />
              Mode Rangement (Put)
            </TabsTrigger>
            <TabsTrigger
              value="config"
              className="data-[state=active]:bg-secondary data-[state=active]:text-secondary-foreground gap-2"
            >
              <Settings className="h-4 w-4" />
              Configuration
            </TabsTrigger>
          </TabsList>

          <TabsContent value="pick" className="flex-1 mt-6">
            <PickToLightMode scannedProductId={scannedProductId} />
          </TabsContent>

          <TabsContent value="put" className="flex-1 mt-6">
            <PutToLightMode scannedProductId={scannedProductId} />
          </TabsContent>

          <TabsContent value="config" className="flex-1 mt-6">
            <ConfigPanel />
          </TabsContent>
        </Tabs>
      </main>
    </div>
  )
}
