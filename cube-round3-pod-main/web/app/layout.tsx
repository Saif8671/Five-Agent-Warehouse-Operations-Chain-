import type { Metadata } from 'next';
import './globals.css';
import Link from 'next/link';
import ThemeToggle from '@/components/ThemeToggle';
import BackgroundShader from '@/components/BackgroundShader';
import UniversalHeader from '@/components/UniversalHeader';

export const metadata: Metadata = {
  title: 'Five-Agent Warehouse Operations Chain',
  description: 'Five-Agent Warehouse Operations Chain for receiving, prep, packing, returns, and recovery operations.',
  icons: {
    icon: '/icon.png',
  },
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" suppressHydrationWarning>
      <head>
        <link rel="icon" href="/icon.png" sizes="any" />
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossOrigin="anonymous" />
        <link
          href="https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,400..700;1,9..40,400..700&family=Plus+Jakarta+Sans:wght@500;600;700;800&family=Inter:ital,opsz,wght@0,14..32,100..900;1,14..32,100..900&family=Instrument+Serif:ital@1&display=swap"
          rel="stylesheet"
        />
      </head>
      <body className="relative flex flex-col min-h-screen antialiased text-slate-900 bg-white" suppressHydrationWarning>
        <BackgroundShader />
        <ThemeToggle />
        <UniversalHeader />
        
        <main className="flex-1 w-full mx-auto relative z-10">
          {children}
        </main>

      </body>
    </html>
  );
}
