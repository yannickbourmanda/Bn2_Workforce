"use client";

import Link from "next/link";
import { useState, type FormEvent } from "react";
import { Eye, EyeOff } from "lucide-react";
import { useTranslations } from "next-intl";
import { BrandMark } from "@/components/brand-mark";
import { LanguageSelector } from "@/components/locale-provider";
import { Button, Field, Feedback, inputClass } from "@/components/workforce/ui";
import { api } from "@/lib/api";

export function InvitationRegistrationForm({ uid, token }: { uid: string | null; token: string | null }) {
  const t = useTranslations();
  const [active, setActive] = useState(false);
  const [loading, setLoading] = useState(false);
  const [passwordVisible, setPasswordVisible] = useState(false);
  const [error, setError] = useState("");
  const invitation = uid && token ? { uid, token } : null;

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = event.currentTarget;
    const values = new FormData(form);
    const password = String(values.get("password"));
    const passwordConfirm = String(values.get("password_confirm"));
    if (password !== passwordConfirm) {
      setError("Passwords do not match.");
      return;
    }
    if (!invitation) return;
    setError("");
    setLoading(true);
    try {
      await api("/auth/invitations/accept", {
        method: "POST",
        body: JSON.stringify({ ...invitation, password, password_confirm: passwordConfirm }),
      });
      setActive(true);
      form.reset();
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Account activation failed.");
    } finally {
      setLoading(false);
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
        <h1 className="mt-8 font-display text-3xl font-semibold">{t("registrationTitle")}</h1>
        <p className="mt-2 text-sm leading-6 text-bn2-muted">{t("registrationHelp")}</p>
        {!invitation && <p className="mt-5 rounded-lg border border-amber-200 bg-amber-50 p-4 text-sm text-amber-950" role="alert">{t("invitationInvalid")}</p>}
        {active && <div className="mt-5"><Feedback>{t("activationSuccess")}</Feedback><Link href="/login" className="mt-4 inline-block text-sm font-semibold text-bn2-blue underline">{t("signIn")}</Link></div>}
        {error && <p className="mt-5 rounded-lg bg-red-50 p-3 text-sm text-red-800" role="alert">{error}</p>}
        {invitation && !active && (
          <form onSubmit={submit} className="mt-6 space-y-4">
            <Field label={t("password")}>
              <span className="relative block">
                <input required minLength={10} name="password" autoComplete="new-password" type={passwordVisible ? "text" : "password"} className={`${inputClass} pe-12`} />
                <button type="button" className="absolute inset-y-0 right-1 grid w-10 place-items-center rounded-md text-bn2-muted focus-visible:outline-2" aria-label={passwordVisible ? t("hidePassword") : t("showPassword")} onClick={() => setPasswordVisible((visible) => !visible)}>
                  {passwordVisible ? <EyeOff size={18} aria-hidden="true" /> : <Eye size={18} aria-hidden="true" />}
                </button>
              </span>
            </Field>
            <Field label={t("confirmPassword")}>
              <input required minLength={10} name="password_confirm" autoComplete="new-password" type={passwordVisible ? "text" : "password"} className={inputClass} />
            </Field>
            <Button className="w-full" disabled={loading}>{loading ? t("activating") : t("activate")}</Button>
          </form>
        )}
        <Link href="/login" className="mt-6 inline-block text-sm font-medium text-bn2-blue underline-offset-4 hover:underline">{t("returnSignIn")}</Link>
      </section>
    </main>
  );
}
