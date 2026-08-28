import { Sidebar } from "@/components/sidebar";
import { Topbar } from "@/components/topbar";
import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "dangocloset · Trend Studio",
  description:
    "Spot emerging fashion trends, pick who to target, and generate print-on-demand designs to drop on Shopify.",
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <div className="flex min-h-screen">
          <Sidebar />
          <div className="flex min-w-0 flex-1 flex-col">
            <Topbar />
            <main className="flex-1 px-6 py-6">{children}</main>
          </div>
        </div>
      </body>
    </html>
  );
}
