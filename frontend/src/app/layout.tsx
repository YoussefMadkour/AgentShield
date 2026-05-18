import type { Metadata } from "next";
import { Geist, Geist_Mono } from "next/font/google";
import Link from "next/link";
import Image from "next/image";
import "./globals.css";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const geistMono = Geist_Mono({
  variable: "--font-geist-mono",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "AgentShield — Guardian Agent Security Platform",
  description: "The Guardian Agent that watches the watchers. Scan, monitor, and protect AI agents.",
  icons: { icon: "/logo.png", apple: "/logo.png" },
  openGraph: {
    title: "AgentShield — Guardian Agent Security Platform",
    description: "5-layer AI agent security platform. Scans skills, audits configs, catches leaked secrets, proxies credentials, and proves it all works.",
    images: [{ url: "/banner.png", width: 1200, height: 630, alt: "AgentShield Banner" }],
  },
  twitter: {
    card: "summary_large_image",
    title: "AgentShield",
    description: "The Guardian Agent That Watches the Watchers",
    images: ["/banner.png"],
  },
};

function Nav() {
  return (
    <nav className="border-b border-border bg-card">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-14">
          <Link href="/" className="flex items-center gap-2">
            <Image src="/logo.png" alt="AgentShield" width={32} height={32} className="rounded-lg" />
            <span className="font-bold text-foreground">AgentShield</span>
          </Link>
          <div className="flex items-center gap-1">
            <Link
              href="/dashboard"
              className="px-3 py-1.5 rounded-md text-sm text-muted-foreground hover:text-foreground hover:bg-accent transition-colors"
            >
              Dashboard
            </Link>
            <Link
              href="/scan"
              className="px-3 py-1.5 rounded-md text-sm text-muted-foreground hover:text-foreground hover:bg-accent transition-colors"
            >
              Scan
            </Link>
            <Link
              href="/posture"
              className="px-3 py-1.5 rounded-md text-sm text-muted-foreground hover:text-foreground hover:bg-accent transition-colors"
            >
              Posture
            </Link>
            <Link
              href="/vault"
              className="px-3 py-1.5 rounded-md text-sm text-muted-foreground hover:text-foreground hover:bg-accent transition-colors"
            >
              Vault
            </Link>
            <Link
              href="/redteam"
              className="px-3 py-1.5 rounded-md text-sm text-red-400 hover:text-red-300 hover:bg-red-500/10 transition-colors"
            >
              Red Team
            </Link>
            <Link
              href="/lobstertrap"
              className="px-3 py-1.5 rounded-md text-sm text-orange-400 hover:text-orange-300 hover:bg-orange-500/10 transition-colors"
            >
              Lobster Trap
            </Link>
          </div>
        </div>
      </div>
    </nav>
  );
}

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html
      lang="en"
      className={`${geistSans.variable} ${geistMono.variable} dark h-full antialiased`}
    >
      <body className="min-h-full flex flex-col bg-background text-foreground">
        <Nav />
        <main className="flex-1 max-w-7xl mx-auto w-full px-4 sm:px-6 lg:px-8 py-6">
          {children}
        </main>
      </body>
    </html>
  );
}
