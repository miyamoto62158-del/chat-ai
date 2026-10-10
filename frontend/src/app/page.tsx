"use client";

import { FormEvent, useEffect, useState } from "react";
import styles from "./page.module.css";

type ApiStatus = "checking" | "connected" | "unavailable";
type Source = {
  title: string;
  url?: string | null;
  category?: string | null;
  updated_at?: string | null;
};
type ChatMessage = {
  role: "user" | "assistant";
  content: string;
  sources?: Source[];
};

const apiBaseUrl = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export default function Home() {
  const [apiStatus, setApiStatus] = useState<ApiStatus>("checking");
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [message, setMessage] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState("");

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

  async function sendMessage(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const question = message.trim();
    if (!question || isLoading) return;

    setMessage("");
    setError("");
    setMessages((current) => [...current, { role: "user", content: question }]);
    setIsLoading(true);

    try {
      const response = await fetch(`${apiBaseUrl}/api/chat`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ message: question }),
      });
      if (!response.ok) {
        throw new Error(
          response.status === 422
            ? "質問は1〜4000文字で入力してください。"
            : "Chat APIでエラーが発生しました。時間をおいて再度お試しください。",
        );
      }
      const result: { answer: string; sources: Source[] } = await response.json();
      setMessages((current) => [
        ...current,
        { role: "assistant", content: result.answer, sources: result.sources },
      ]);
    } catch (caught) {
      setError(
        caught instanceof Error
          ? caught.message
          : "Backendに接続できません。起動状態を確認してください。",
      );
    } finally {
      setIsLoading(false);
    }
  }

  const statusMessage = {
    checking: "Backendに接続しています…",
    connected: "Backendに接続しました",
    unavailable: "Backendに接続できません。起動状態を確認してください。",
  }[apiStatus];

  return (
    <main className={styles.main}>
      <section className={styles.chat}>
        <header className={styles.header}>
          <div>
            <p className={styles.eyebrow}>IT SUPPORT</p>
            <h1>社内ITヘルプデスクRAGアシスタント</h1>
            <p className={styles.description}>
              社内ITに関する質問に、FAQを根拠として回答します。
            </p>
          </div>
          <p
            className={styles.status}
            data-status={apiStatus}
            role="status"
            aria-live="polite"
          >
            {statusMessage}
          </p>
        </header>

        <div className={styles.conversation} role="log" aria-live="polite">
          {messages.length === 0 && (
            <p className={styles.empty}>
              例：「VPNに接続できないときは？」と入力してみてください。
            </p>
          )}
          {messages.map((chatMessage, index) => (
            <article
              className={styles.message}
              data-role={chatMessage.role}
              key={`${chatMessage.role}-${index}`}
            >
              <p className={styles.messageLabel}>
                {chatMessage.role === "user" ? "あなた" : "ITヘルプデスク"}
              </p>
              <p className={styles.messageContent}>{chatMessage.content}</p>
              {chatMessage.sources && chatMessage.sources.length > 0 && (
                <section className={styles.sources} aria-label="参考情報">
                  <h2>参考情報</h2>
                  <ul>
                    {chatMessage.sources.map((source) => (
                      <li key={`${source.title}-${source.url ?? ""}`}>
                        {source.url ? (
                          <a href={source.url} target="_blank" rel="noreferrer">
                            {source.title}
                          </a>
                        ) : (
                          source.title
                        )}
                        {source.category && `（${source.category}）`}
                      </li>
                    ))}
                  </ul>
                </section>
              )}
            </article>
          ))}
          {isLoading && (
            <p className={styles.loading} role="status">
              回答を取得しています…
            </p>
          )}
        </div>

        <form className={styles.form} onSubmit={sendMessage}>
          <label className={styles.inputLabel} htmlFor="chat-message">
            困っていること
          </label>
          <textarea
            id="chat-message"
            name="message"
            value={message}
            onChange={(event) => setMessage(event.target.value)}
            placeholder="例：スマートフォンを変えたら認証できなくなりました"
            maxLength={4000}
            rows={3}
            disabled={isLoading}
          />
          <div className={styles.formFooter}>
            <p className={styles.hint}>最大4000文字</p>
            <button type="submit" disabled={isLoading || !message.trim()}>
              {isLoading ? "送信中…" : "質問する"}
            </button>
          </div>
          {error && (
            <p className={styles.error} role="alert">
              {error}
            </p>
          )}
        </form>
        <p className={styles.demoNotice}>
          サンプルFAQを使用しています。個人情報、パスワード、認証コードは入力しないでください。
        </p>
      </section>
    </main>
  );
}
