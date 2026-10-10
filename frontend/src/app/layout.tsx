import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "社内ITヘルプデスクRAGアシスタント",
  description: "社内IT FAQをRAGで検索し、根拠と出典を示して回答するアシスタント",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="ja">
      <body>{children}</body>
    </html>
  );
}
