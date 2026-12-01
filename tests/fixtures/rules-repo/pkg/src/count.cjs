/* eslint no-redeclare: "off" */
function count(list) {
  let seen = 0;
  for (const n of list) {
    seen += n === undefined ? 0 : 1;
  }
  return seen;
}
module.exports = { count };
