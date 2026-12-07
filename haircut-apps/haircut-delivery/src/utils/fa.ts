const FA_DIGITS = ["۰", "۱", "۲", "۳", "۴", "۵", "۶", "۷", "۸", "۹"];

/** تبدیل ارقام لاتین به فارسی */
export function toFa(input: string | number): string {
  return String(input).replace(/[0-9]/g, (d) => FA_DIGITS[Number(d)]);
}

/** تبدیل عدد درجه به متن فارسی با نیم‌فاصلهٔ استاندارد */
export function degreesFa(value: number): string {
  const rounded = Math.round(value);
  return toFa(rounded);
}
