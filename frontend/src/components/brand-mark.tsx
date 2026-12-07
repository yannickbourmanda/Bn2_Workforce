import Image from "next/image";

type BrandMarkProps = {
  size: number;
  priority?: boolean;
  className?: string;
};

export function BrandMark({ size, priority = false, className }: BrandMarkProps) {
  return (
    <Image
      src="/brand/bn2-smart-logo.png"
      alt="BN2 SMART"
      width={884}
      height={884}
      priority={priority}
      className={className}
      style={{ width: size, height: size, objectFit: "contain" }}
    />
  );
}
