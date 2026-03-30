export type MoneyLike =
  | { amount?: string | number; currency?: string }
  | string
  | number
  | null
  | undefined;
