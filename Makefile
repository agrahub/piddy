CC = gcc
CFLAGS = -std=c99 -O2 -Wall -Wextra -Werror -fPIC

build-linux:
	$(CC) $(CFLAGS) -shared src/piddy.c -o src/piddy/libpiddy.so

build-win:
	$(CC) -std=c99 -O2 -Wall -Wextra -Werror -shared src/piddy.c -o src/piddy/piddy.dll

clean:
	rm -f src/piddy/libpiddy.so src/piddy/piddy.dll src/*.o
