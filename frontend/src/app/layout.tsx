import type { Metadata } from "next";
import "./globals.css";
import Sidebar from "@/components/Sidebar";

export const metadata: Metadata = {
  title: "SwingAI — AI-Powered NSE Swing Trading Platform",
  description: "Production-grade AI swing trading platform for the Indian NSE stock market. Scan 150+ F&O stocks, generate Top 5 high-probability trades with advanced technical analysis, AI scoring, and risk management.",
  keywords: "NSE, swing trading, AI trading, stock market India, NIFTY, F&O, technical analysis",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" data-theme="dark">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
        <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet" />
      </head>
      <body>
        <div className="grid-bg" />
        <Sidebar />
        <main
          style={{
            marginLeft: '260px',
            minHeight: '100vh',
            padding: '24px 32px',
            position: 'relative',
            zIndex: 1,
          }}
        >
          {children}
        </main>
      </body>
    </html>
  );
}
