/**
 * The days and the moments of the proleptic Gregorian calendar, as the module `datetime` of Python
 * reads them. The format `date` of the record registry admits a day, and the exemption of the YAML
 * scalars specification admits a day and a moment.
 */

/** Whether a day exists in the proleptic Gregorian calendar, as `datetime.date` requires. */
export function isDay(year: number, month: number, day: number): boolean {
  const leap = (year % 4 === 0 && year % 100 !== 0) || year % 400 === 0;
  const days = [31, leap ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
  return year >= 1 && day >= 1 && day <= (days[month - 1] ?? 0);
}

/** A day of the calendar, as `datetime.date.fromisoformat` reads `YYYY-MM-DD`. */
export function isDate(text: string): boolean {
  const parts = /^([0-9]{4})-([0-9]{2})-([0-9]{2})$/.exec(text);
  return parts !== null && isDay(Number(parts[1]), Number(parts[2]), Number(parts[3]));
}

/**
 * A moment of the calendar, as `datetime.datetime.fromisoformat` reads `YYYY-MM-DDThh:mm:ss` with
 * a numeric offset `+hh:mm` or `-hh:mm`, or none. Python checks the hour, the minute and the second
 * of the time, and requires an offset strictly shorter than 24 hours, without checking its minutes
 * alone.
 */
export function isMoment(text: string): boolean {
  const parts =
    /^([0-9]{4})-([0-9]{2})-([0-9]{2})T([0-9]{2}):([0-9]{2}):([0-9]{2})(?:[-+]([0-9]{2}):([0-9]{2}))?$/.exec(
      text,
    );
  if (parts === null || !isDay(Number(parts[1]), Number(parts[2]), Number(parts[3]))) return false;
  const [hour, minute, second] = [Number(parts[4]), Number(parts[5]), Number(parts[6])];
  const offset = Number(parts[7] ?? "0") * 60 + Number(parts[8] ?? "0");
  return hour <= 23 && minute <= 59 && second <= 59 && offset < 24 * 60;
}
