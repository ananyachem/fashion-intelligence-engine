import { clsx, type ClassValue } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export const STAGE_STYLES: Record<string, string> = {
  early: "bg-emerald-50 text-emerald-700 border-emerald-200",
  rising: "bg-blue-50 text-blue-700 border-blue-200",
  peak: "bg-amber-50 text-amber-700 border-amber-200",
  declining: "bg-rose-50 text-rose-700 border-rose-200",
};

export const VALIDATION_STYLES: Record<string, string> = {
  validated: "bg-emerald-50 text-emerald-700 border-emerald-200",
  emerging: "bg-blue-50 text-blue-700 border-blue-200",
  unconfirmed: "bg-amber-50 text-amber-700 border-amber-200",
  noise: "bg-rose-50 text-rose-700 border-rose-200",
};

export function pct(n: number) {
  return `${Math.round(n * 100)}%`;
}
