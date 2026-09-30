"use client";

import { useEffect, useState } from "react";
import styles from "./page.module.css";

type ApiStatus = "checking" | "connected" | "unavailable";

const apiBaseUrl = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export default function Home() {
  const [apiStatus, setApiStatus] = useState<ApiStatus>("checking");

  useEffect(() => {
    const controller = new AbortController();

    fetch(`${apiBaseUrl}/health`, { signal: controller.signal })
      .then((response) => {
        if (!response.ok) {
          throw new Error("Backend health check failed");
        }
        setApiStatus("connected");
      })
      .catch(() => {
        if (!controller.signal.aborted) {
          setApiStatus("unavailable");
        }
      });

    return () => controller.abort();
  }, []);

  const statusMessage = {
    checking: "Backendに接続しています…",
    connected: "Backendに接続しました",
    unavailable: "Backendに接続できません。起動状態を確認してください。",
  }[apiStatus];

  return (
    <main className={styles.main}>
      <section className={styles.card}>
        <p className={styles.eyebrow}>SHIROPRO AI</p>
        <h1>城プロ攻略チャット</h1>
        <p className={styles.description}>
          攻略情報を検索し、根拠とともに回答するチャットアプリです。
        </p>
        <p
          className={styles.status}
          data-status={apiStatus}
          role="status"
          aria-live="polite"
        >
          {statusMessage}
        </p>
      </section>
    </main>
  );
}
