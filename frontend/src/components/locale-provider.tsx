"use client";

import { NextIntlClientProvider } from "next-intl";
import { useTranslations } from "next-intl";
import { createContext, useCallback, useContext, useEffect, useId, useMemo, useState, useSyncExternalStore, type ReactNode } from "react";
import { api } from "@/lib/api";
import { useAuth } from "@/components/auth-provider";
import { isLocale, localeNames, locales, messages, type Locale } from "@/i18n/messages";

type LocaleContextValue = {
  locale: Locale;
  setLocale: (locale: Locale) => Promise<void>;
};

const LocaleContext = createContext<LocaleContextValue | null>(null);
const STORAGE_KEY = "bn2-workforce-language";
const LOCALE_EVENT = "bn2-workforce-language-change";

function storedLocale(): Locale {
  if (typeof window === "undefined") return "en";
  const stored = window.localStorage.getItem(STORAGE_KEY);
  if (stored && isLocale(stored)) return stored;
  return navigator.languages.find(isLocale) ?? "en";
}

function subscribeLocale(listener: () => void) {
  window.addEventListener("storage", listener);
  window.addEventListener(LOCALE_EVENT, listener);
  return () => {
    window.removeEventListener("storage", listener);
    window.removeEventListener(LOCALE_EVENT, listener);
  };
}

export function LocaleProvider({ children }: { children: ReactNode }) {
  const { user } = useAuth();
  const browserLocale = useSyncExternalStore(subscribeLocale, storedLocale, () => "en" as Locale);
  const [selectedLocale, setSelectedLocale] = useState<Locale | null>(null);
  const preferred = user?.preferences?.language;
  const locale = selectedLocale ?? (preferred && isLocale(preferred) ? preferred : browserLocale);

  useEffect(() => {
    document.documentElement.lang = locale;
    document.documentElement.dir = locale === "ar" ? "rtl" : "ltr";
  }, [locale]);

  const setLocale = useCallback(async (next: Locale) => {
    setSelectedLocale(next);
    window.localStorage.setItem(STORAGE_KEY, next);
    window.dispatchEvent(new Event(LOCALE_EVENT));
    if (user) {
      await api("/auth/preferences", {
        method: "PATCH",
        body: JSON.stringify({ language: next }),
      });
    }
  }, [user]);

  const context = useMemo(() => ({ locale, setLocale }), [locale, setLocale]);
  const timeZone = user?.preferences?.timezone || "UTC";
  return (
    <LocaleContext.Provider value={context}>
      <NextIntlClientProvider locale={locale} messages={messages[locale]} timeZone={timeZone}>
        {children}
      </NextIntlClientProvider>
    </LocaleContext.Provider>
  );
}

export function useLocalePreference() {
  const value = useContext(LocaleContext);
  if (!value) throw new Error("useLocalePreference must be used within LocaleProvider.");
  return value;
}

export function LanguageSelector({ className = "" }: { className?: string }) {
  const { locale, setLocale } = useLocalePreference();
  const t = useTranslations();
  const id = useId();
  const [error, setError] = useState("");

  async function change(value: string) {
    if (!isLocale(value)) return;
    setError("");
    try {
      await setLocale(value);
    } catch {
      setError("languageSaveError");
    }
  }

  return (
    <div className={className}>
      <label className="sr-only" htmlFor={id}>{t("language")}</label>
      <select
        id={id}
        aria-label={t("language")}
        value={locale}
        onChange={(event) => void change(event.target.value)}
        className="min-h-10 rounded-lg border border-bn2-border bg-white px-3 text-sm text-bn2-navy focus-visible:outline-2 focus-visible:outline-bn2-blue"
      >
        {locales.map((option) => (
          <option value={option} key={option}>{localeNames[option]}</option>
        ))}
      </select>
      {error && <span className="sr-only" role="alert">{t(error)}</span>}
    </div>
  );
}
