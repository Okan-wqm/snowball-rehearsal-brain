function total(list) {
  let sum = 0;
  for (const n of list) {
    sum += n;
  }
  return sum;
}
module.exports = { total };
