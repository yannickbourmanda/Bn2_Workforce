"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState, type FormEvent } from "react";
import { Eye, EyeOff } from "lucide-react";
import { useTranslations } from "next-intl";
import { BrandMark } from "@/components/brand-mark";
import { useAuth } from "@/components/auth-provider";
import { LanguageSelector } from "@/components/locale-provider";
import { Button, Field, LoadingState, inputClass } from "@/components/workforce/ui";

export default function LoginPage() {
  const { login, state, user } = useAuth();
  const t = useTranslations();
  const router = useRouter();
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [passwordVisible, setPasswordVisible] = useState(false);

  useEffect(() => {
    if (user && state === "authenticated") router.replace("/dashboard");
  }, [router, state, user]);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const form = new FormData(event.currentTarget);
    setLoading(true);
    setError("");
    try {
      await login(String(form.get("email")).trim(), String(form.get("password")));
      router.replace("/dashboard");
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Sign-in failed.");
    } finally {
      setLoading(false);
    }
  }

  if (state === "checking" || (state === "authenticated" && user)) {
    return <main className="grid min-h-screen place-items-center"><LoadingState label="Checking your session..." /></main>;
  }

  return (
    <main className="grid min-h-screen bg-white lg:grid-cols-[minmax(0,1fr)_480px]">
      <section className="hidden flex-col justify-between bg-bn2-navy p-12 text-white lg:flex xl:p-16">
        <div>
          <BrandMark size={168} priority />
          <h1 className="mt-8 font-display text-2xl font-semibold">{t("product")}</h1>
        </div>
        <div className="max-w-2xl">
          <p className="font-display text-5xl font-semibold leading-tight xl:text-6xl">{t("tagline")}</p>
          <p className="mt-5 max-w-xl text-lg leading-8 text-slate-300">{t("intro")}</p>
        </div>
        <span aria-hidden="true" />
      </section>
      <section className="relative flex items-center justify-center px-6 py-16">
        <div className="absolute right-5 top-5">
          <LanguageSelector />
        </div>
        <form onSubmit={submit} className="w-full max-w-sm space-y-5">
          <div className="mb-8 flex flex-col items-center gap-3 text-center lg:hidden">
            <BrandMark size={104} priority />
            <span className="font-semibold text-bn2-navy">{t("product")}</span>
          </div>
          <div>
            <h2 className="font-display text-3xl font-semibold text-bn2-navy">{t("signIn")}</h2>
          </div>
          {error && <p className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800" role="alert">{error}</p>}
          <Field label={t("email")}>
            <input autoComplete="username" className={inputClass} name="email" type="email" required maxLength={254} />
          </Field>
          <Field label={t("password")}>
            <span className="relative block">
              <input autoComplete="current-password" className={`${inputClass} pe-12`} name="password" type={passwordVisible ? "text" : "password"} required />
              <button
                type="button"
                aria-label={passwordVisible ? t("hidePassword") : t("showPassword")}
                aria-pressed={passwordVisible}
                onClick={() => setPasswordVisible((visible) => !visible)}
                className="absolute inset-y-0 right-1 grid w-10 place-items-center rounded-md text-bn2-muted focus-visible:outline-2 focus-visible:outline-bn2-blue"
              >
                {passwordVisible ? <EyeOff size={18} aria-hidden="true" /> : <Eye size={18} aria-hidden="true" />}
              </button>
            </span>
          </Field>
          <Button type="submit" className="w-full" disabled={loading}>
            {loading ? t("signingIn") : t("signIn")}
          </Button>
          <div className="text-center">
            <Link href="/forgot-password" className="text-sm font-medium text-bn2-blue underline-offset-4 hover:underline">{t("forgotPassword")}</Link>
          </div>
          <div className="border-t border-bn2-border pt-4 text-center">
            <Link href="/register" className="text-sm font-medium text-bn2-blue underline-offset-4 hover:underline">{t("invitationLink")}</Link>
          </div>
        </form>
      </section>
    </main>
  );
}
