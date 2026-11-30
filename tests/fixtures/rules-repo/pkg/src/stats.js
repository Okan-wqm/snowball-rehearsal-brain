export function mean(list) {
  let sum = 0;
  for (const n of list) {
    sum += n;
  }
  const count = list.length;
  return count === 0 ? 0 : sum / count;
}
