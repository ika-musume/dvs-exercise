import subprocess
import threading
import time

from read import frames


class Camera:
    def __init__(self, callback):
        self.callback = callback
        self.stop = False
        self.p = None
        self.thread = threading.Thread(target=self.run, daemon=True)
        self.thread.start()

    def run(self):
        while not self.stop:
            self.p = subprocess.Popen(
                ["./board", "sh /tmp/sensor.sh"], stdout=subprocess.PIPE
            )
            try:
                for a in frames(self.p.stdout):
                    if self.stop:
                        break
                    self.callback(time.monotonic(), a)
            except Exception as err:
                print("stream:", err, flush=True)
            finally:
                self.p.terminate()
                self.p.stdout.close()
                self.p.wait()
            time.sleep(1)

    def close(self):
        self.stop = True
        if self.p:
            self.p.terminate()
        self.thread.join(2)
