// Pages serves the files. Only /api goes further, to the Python Worker.
export default {
  fetch(request, env) {
    return env.SIMULATOR.fetch(request);
  },
};
