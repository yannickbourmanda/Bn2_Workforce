"use client";

import { useCallback, useEffect, useState } from "react";
import { api, apiPage, type ApiPage } from "@/lib/api";

export function useApiList<T>(path: string) {
  const [state, setState] = useState<{
    key: string;
    data: ApiPage<T>;
    error: null;
  } | {
    key: string;
    data: null;
    error: string;
  } | null>(null);
  const [revision, setRevision] = useState(0);
  const reload = useCallback(() => setRevision((value) => value + 1), []);
  const key = `${path}#${revision}`;

  useEffect(() => {
    let active = true;
    api<ApiPage<T> | T[]>(path)
      .then((payload) => {
        if (active) setState({ key, data: apiPage(payload), error: null });
      })
      .catch((reason: unknown) => {
        if (!active) return;
        setState({
          key,
          data: null,
          error: reason instanceof Error ? reason.message : "Could not load records.",
        });
      });
    return () => {
      active = false;
    };
  }, [key, path]);

  const current = state?.key === key ? state : null;
  return {
    data: current?.data ?? null,
    loading: current === null,
    error: current?.error ?? null,
    reload,
  };
}
