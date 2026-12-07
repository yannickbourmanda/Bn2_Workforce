"use client";

import Image from "next/image";
import { useState } from "react";
import { API_URL } from "@/lib/api";

type ProfileAvatarProps = {
  imageUrl?: string | null;
  name: string;
  size?: number;
  className?: string;
};

export function ProfileAvatar({ imageUrl, name, size = 40, className = "" }: ProfileAvatarProps) {
  const [failedUrl, setFailedUrl] = useState<string | null>(null);
  const initials = name.trim().split(/\s+/).slice(0, 2).map((part) => part[0] ?? "").join("").toUpperCase() || "?";
  const src = imageUrl
    ? imageUrl.startsWith("http://") || imageUrl.startsWith("https://")
      ? imageUrl
      : `${API_URL}${imageUrl.startsWith("/") ? imageUrl : `/${imageUrl}`}`
    : null;

  if (!src || failedUrl === src) {
    return (
      <span
        role="img"
        aria-label={name}
        className={`grid shrink-0 place-items-center rounded-full bg-bn2-blue font-semibold text-white ${className}`}
        style={{ width: size, height: size, fontSize: Math.max(12, Math.round(size * 0.32)) }}
      >
        {initials}
      </span>
    );
  }

  return (
    <Image
      src={src}
      alt={name}
      width={size}
      height={size}
      unoptimized
      onError={() => setFailedUrl(src)}
      className={`shrink-0 rounded-full object-cover ${className}`}
      style={{ width: size, height: size }}
    />
  );
}
