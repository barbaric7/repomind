import type { Metadata } from "next";
import { GeistSans } from "geist/font/sans";
import { GeistMono } from "geist/font/mono";
import "./globals.css";
import { cn } from "@/lib/utils";
import { Providers } from "./providers";

export const metadata: Metadata = {
  title: "RepoMind",
  description:
    "Transform any GitHub repository into a structured knowledge graph.",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html
      lang="en"
      className={cn("dark", GeistSans.variable, GeistMono.variable, "font-sans")}
    >
      <body className="bg-zinc-950 font-sans text-zinc-50 antialiased">
        <Providers>{children}</Providers>
      </body>
    </html>
  );
}
