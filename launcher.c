// Runs app.py inside PonderLog.app's own process, so macOS shows "PonderLog" (not "Python") in the Dock and menu bar.
#include <Python.h>
#include <stdlib.h>

int main(int argc, char **argv) {
    setenv("PYTHONPATH", SITE_PACKAGES ":" PROJECT_DIR, 1);
    char *args[] = {argv[0], PROJECT_DIR "/app.py", NULL};
    return Py_BytesMain(2, args);
}
