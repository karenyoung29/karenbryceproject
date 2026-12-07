/* Saved playlists page: viewfinder timecode, cassette row and J-card. */
(() => {
  /* ---------- Timecode: counts up HH:MM:SS from page load ---------- */
  const timecode = document.getElementById("timecode");
  if (timecode) {
    const start = Date.now();
    const pad = (n) => String(n).padStart(2, "0");
    setInterval(() => {
      const s = Math.floor((Date.now() - start) / 1000);
      timecode.textContent = `${pad(Math.floor(s / 3600))}:${pad(Math.floor(s / 60) % 60)}:${pad(s % 60)}`;
    }, 1000);
  }

  /* ---------- Cassette row setup (skipped on empty/error pages) ---------- */
  const row = document.getElementById("cassetteRow");
  if (!row) return;
  const tapes = Array.from(row.querySelectorAll(".cassette"));
  const tracklists = Array.from(document.querySelectorAll(".tracklist"));
  let activeIndex = -1;
  const arrowPrev = document.getElementById("arrowPrev");
  const arrowNext = document.getElementById("arrowNext");

  /* ---------- Active cassette: add the "active" class and show its J-card ---------- */
  function setActive(index) {
    if (index === activeIndex || index < 0) return;
    activeIndex = index;
    tapes.forEach((tape, i) => {
      tape.classList.toggle("active", i === index);
      // Cassettes left/right of the active one turn toward the center (3D look)
      tape.classList.toggle("left-of-active", i < index);
      tape.classList.toggle("right-of-active", i > index);
    });
    tracklists.forEach((list, i) => { list.hidden = i !== index; });
    // Arrows: dim and disable at the first/last cassette
    if (arrowPrev) arrowPrev.disabled = index === 0;
    if (arrowNext) arrowNext.disabled = index === tapes.length - 1;
  }

  /* Find the cassette whose center is closest to the row's horizontal center.
     Scaling happens around each cassette's center, so the centers stay accurate. */
  function closestToCenter() {
    const box = row.getBoundingClientRect();
    const middle = box.left + box.width / 2;
    let best = 0;
    let bestDistance = Infinity;
    tapes.forEach((tape, i) => {
      const r = tape.getBoundingClientRect();
      const distance = Math.abs(r.left + r.width / 2 - middle);
      if (distance < bestDistance) { bestDistance = distance; best = i; }
    });
    return best;
  }

  /* ---------- Scrolling: re-check the active cassette once per frame ---------- */
  let frameQueued = false;
  row.addEventListener("scroll", () => {
    if (frameQueued) return;
    frameQueued = true;
    requestAnimationFrame(() => {
      frameQueued = false;
      setActive(closestToCenter());
    });
  }, { passive: true });
  window.addEventListener("resize", () => setActive(closestToCenter()));

  /* ---------- Click: smoothly scroll a cassette to the center ---------- */
  function centerTape(index) {
    const tape = tapes[index];
    row.scrollTo({
      left: tape.offsetLeft + tape.offsetWidth / 2 - row.clientWidth / 2,
      behavior: "smooth",
    });
  }
  tapes.forEach((tape, i) => tape.addEventListener("click", () => centerTape(i)));

  /* ---------- Side arrows: move one cassette left or right ---------- */
  arrowPrev.addEventListener("click", () => { if (activeIndex > 0) centerTape(activeIndex - 1); });
  arrowNext.addEventListener("click", () => { if (activeIndex < tapes.length - 1) centerTape(activeIndex + 1); });

  /* ---------- Master list: centered pop-out with every playlist ----------
     Uses the built-in <dialog> element (centered, dark backdrop, Esc closes). */
  const masterList = document.getElementById("masterList");
  document.getElementById("listTab").addEventListener("click", () => masterList.showModal());
  document.getElementById("masterClose").addEventListener("click", () => masterList.close());
  // Clicking the dark backdrop (outside the panel) closes it
  masterList.addEventListener("click", (event) => {
    if (event.target === masterList) masterList.close();
  });
  // Picking a playlist closes the list and scrolls that cassette to the center
  masterList.querySelectorAll(".master-item").forEach((item) => {
    item.addEventListener("click", () => {
      masterList.close();
      centerTape(Number(item.dataset.index));
    });
  });

  /* ---------- Mouse wheel: vertical wheel movement scrolls the row sideways ----------
     With mandatory snapping, small scroll amounts snap straight back, so wheel
     movement is added up and moves one cassette at a time. Sideways trackpad
     swipes (deltaX) are left to the browser. At the first or last cassette the
     wheel scrolls the page as usual, so the J-card below can still be reached. */
  const WHEEL_STEP = 30;   // how much wheel movement counts as one step
  const WHEEL_PAUSE = 350; // ms to ignore the wheel after each step
  let wheelTotal = 0;
  let wheelLocked = false;
  row.addEventListener("wheel", (event) => {
    if (Math.abs(event.deltaY) <= Math.abs(event.deltaX)) return;
    const direction = Math.sign(event.deltaY);
    const next = activeIndex + direction;
    if (!wheelLocked && (next < 0 || next >= tapes.length)) return;
    event.preventDefault();
    if (wheelLocked) return;
    wheelTotal += event.deltaY;
    if (Math.abs(wheelTotal) < WHEEL_STEP) return;
    wheelTotal = 0;
    wheelLocked = true;
    centerTape(next);
    setTimeout(() => { wheelLocked = false; }, WHEEL_PAUSE);
  }, { passive: false });

  /* ---------- Start with the first cassette active ---------- */
  setActive(closestToCenter());
})();
