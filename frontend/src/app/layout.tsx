import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "城プロ攻略チャット",
  description: "御城プロジェクト：REの攻略情報を根拠付きで回答するチャットアプリ",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="ja">
      <body>{children}</body>
    </html>
  );
}
