CC = gcc
CFLAGS = -std=c99 -O2 -Wall -Wextra -Werror -fPIC

build-linux:
	$(CC) $(CFLAGS) -shared src/piddy.c -o src/libpiddy.so

build-win:
	$(CC) -std=c99 -O2 -Wall -Wextra -Werror -shared src/piddy.c -o src/piddy.dll

clean:
	rm -f src/libpiddy.so src/piddy.dll src/*.o
