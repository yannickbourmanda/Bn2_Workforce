"use client";

import Link from "next/link";
import { useEffect, useState, type FormEvent } from "react";
import { Eye, EyeOff } from "lucide-react";
import { useTranslations } from "next-intl";
import { BrandMark } from "@/components/brand-mark";
import { LanguageSelector } from "@/components/locale-provider";
import { Button, Field, Feedback, inputClass } from "@/components/workforce/ui";
import { api } from "@/lib/api";

export function ResetPasswordForm({ uid, token }: { uid: string | null; token: string | null }) {
  const t = useTranslations();
  const [checking, setChecking] = useState(Boolean(uid && token));
  const [valid, setValid] = useState(false);
  const [success, setSuccess] = useState(false);
  const [visible, setVisible] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!uid || !token) {
      return;
    }
    api("/auth/password/reset/validate", {
      method: "POST",
      body: JSON.stringify({ uid, token }),
    }).then(() => setValid(true)).catch((reason) => {
      setValid(false);
      setError(reason instanceof Error ? reason.message : "This password reset link is invalid or has expired.");
    }).finally(() => setChecking(false));
  }, [uid, token]);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const values = new FormData(form);
    const newPassword = String(values.get("new_password"));
    const confirmPassword = String(values.get("confirm_password"));
    if (newPassword !== confirmPassword) {
      setError("Passwords do not match.");
      return;
    }
    setError("");
    try {
      await api("/auth/password/reset/confirm", {
        method: "POST",
        body: JSON.stringify({
          uid,
          token,
          new_password: newPassword,
          new_password_confirm: confirmPassword,
        }),
      });
      setSuccess(true);
      form.reset();
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Password could not be reset.");
    }
  }

  return (
    <main className="relative grid min-h-screen place-items-center bg-bn2-background px-5 py-12">
      <div className="absolute right-5 top-5"><LanguageSelector /></div>
      <section className="w-full max-w-md rounded-2xl border border-bn2-border bg-white p-7 shadow-sm sm:p-9">
        <Link href="/login" className="inline-flex items-center gap-3">
          <BrandMark size={68} />
          <span className="font-semibold text-bn2-navy">{t("product")}</span>
        </Link>
        <h1 className="mt-8 font-display text-3xl font-semibold">Set new password</h1>
        {checking && <p className="mt-5 text-sm text-bn2-muted" role="status">Validating reset link…</p>}
        {!checking && !valid && !success && (
          <p className="mt-5 rounded-lg border border-amber-200 bg-amber-50 p-4 text-sm text-amber-950" role="alert">
            {error || "This password reset link is invalid or has expired."}
          </p>
        )}
        {success && (
          <div className="mt-5 space-y-4">
            <Feedback>Password updated. Sign in with your new password.</Feedback>
            <Link href="/login" className="inline-block text-sm font-semibold text-bn2-blue underline">Sign in</Link>
          </div>
        )}
        {valid && !success && (
          <form onSubmit={submit} className="mt-6 space-y-4">
            {error && <Feedback tone="error">{error}</Feedback>}
            <Field label="New password">
              <span className="relative block">
                <input name="new_password" required minLength={10} autoComplete="new-password" type={visible ? "text" : "password"} className={`${inputClass} pe-12`} />
                <button type="button" aria-label={visible ? "Hide password" : "Show password"} onClick={() => setVisible((value) => !value)} className="absolute inset-y-0 right-1 grid w-10 place-items-center text-bn2-muted">
                  {visible ? <EyeOff size={18} /> : <Eye size={18} />}
                </button>
              </span>
            </Field>
            <Field label="Confirm new password">
              <input name="confirm_password" required minLength={10} autoComplete="new-password" type={visible ? "text" : "password"} className={inputClass} />
            </Field>
            <Button type="submit" className="w-full">Update password</Button>
          </form>
        )}
        <Link href="/login" className="mt-6 inline-block text-sm font-medium text-bn2-blue underline-offset-4 hover:underline">{t("returnSignIn")}</Link>
      </section>
    </main>
  );
}
