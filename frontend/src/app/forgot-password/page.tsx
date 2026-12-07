"use client";

import Link from "next/link";
import { useState, type FormEvent } from "react";
import { useTranslations } from "next-intl";
import { BrandMark } from "@/components/brand-mark";
import { LanguageSelector } from "@/components/locale-provider";
import { Button, Field, Feedback, inputClass } from "@/components/workforce/ui";
import { api } from "@/lib/api";

export default function ForgotPasswordPage() {
  const t = useTranslations();
  const [loading, setLoading] = useState(false);
  const [submitted, setSubmitted] = useState(false);
  const [error, setError] = useState("");

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const email = String(new FormData(form).get("email") ?? "").trim();
    setLoading(true);
    setError("");
    try {
      await api<{ message: string }>("/auth/password/reset", {
        method: "POST",
        body: JSON.stringify({ email }),
      });
      setSubmitted(true);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Password reset could not be requested.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="relative grid min-h-screen place-items-center bg-bn2-background px-5 py-10">
      <div className="absolute right-5 top-5"><LanguageSelector /></div>
      <section className="w-full max-w-md rounded-2xl border border-bn2-border bg-white p-7 shadow-sm sm:p-9">
        <Link href="/login" className="inline-flex items-center gap-3">
          <BrandMark size={68} />
          <span className="font-semibold text-bn2-navy">{t("product")}</span>
        </Link>
        <h1 className="mt-8 font-display text-3xl font-semibold">{t("recoveryTitle")}</h1>
        {submitted ? (
          <Feedback>Instructions will be delivered if an eligible account exists.</Feedback>
        ) : (
          <form onSubmit={submit} className="mt-6 space-y-4">
            <p className="text-sm leading-6 text-bn2-muted">
              Enter the email address for your account. You will receive a time-limited reset link if eligible.
            </p>
            {error && <Feedback tone="error">{error}</Feedback>}
            <Field label={t("email")}>
              <input name="email" type="email" required maxLength={254} autoComplete="email" className={inputClass} />
            </Field>
            <Button type="submit" className="w-full" disabled={loading}>
              {loading ? t("submitting") : t("requestReset")}
            </Button>
          </form>
        )}
        <Link href="/login" className="mt-6 inline-block text-sm font-medium text-bn2-blue underline-offset-4 hover:underline">{t("returnSignIn")}</Link>
      </section>
    </main>
  );
}
