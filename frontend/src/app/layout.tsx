import type { Metadata } from "next";
import "./globals.css";
import { AuthProvider } from "@/components/auth-provider";
import { LocaleProvider } from "@/components/locale-provider";

export const metadata: Metadata = {
  title: "BN2 Workforce",
  description: "Workforce management",
  referrer: "no-referrer",
  icons: {
    icon: "/brand/bn2-smart-logo.png",
    apple: "/brand/bn2-smart-logo.png",
  },
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en" className="h-full">
      <body className="min-h-full">
        <AuthProvider>
          <LocaleProvider>{children}</LocaleProvider>
        </AuthProvider>
      </body>
    </html>
  );
}
