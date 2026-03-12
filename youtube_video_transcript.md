


Search in video
0:04
hello in this video I am going to
0:06
present a simple program for creating
0:08
secret anaglyph messages it can be handy
0:12
for various treasure hunts or as a fun
0:14
trick originally I did not intend to
0:18
write a new program I thought I would
0:20
Google some online app or template but I
0:23
was wrong
0:24
it turned out that the secret anaglyph
0:26
messages I found were not secret enough
0:29
as you can see the so-called secret
0:31
message is quite visible even without
0:34
the glasses so that I wrote a simple
0:36
JavaScript program using Khan Academy
0:38
environment
0:39
thanks to Khan Academy anyone can not
0:42
only use the program but also browse and
0:45
edit the code first I will show how to
0:48
use the program then I will explain the
0:51
UH negative principles behind the code
0:53
once you open the link you will see the
0:56
code on the left and the resulting image
0:58
on the right the message can be seen
1:00
through the red class of classic red
1:02
cyan glasses so first off you can edit
1:06
the secret message just make sure you
1:08
are using only capitals numbers and
1:10
spaces it is a simple app using the
1:13
restart button you can regenerate the
1:15
random pixels now let's see what we've
1:17
got the message is there but it is not
1:20
in the middle of the image and there is
1:22
a free space for more text to fix this
1:25
we can either enlarge the pixels since
1:28
each letter has a fixed pixel size or we
1:31
can increase the padding that will move
1:33
the whole message down and right
1:38
to get the message to the right spot you
1:40
will probably need to look through the
1:42
red glass last but not least you can
1:46
change the difficulty the difficulty
1:48
makes even the message part of the image
1:50
more random and harder to read with the
1:54
difficulty 10 we can see that there is
1:57
something in the image but we cannot
1:58
really read it with lower difficulty for
2:02
example for the message is readable it
2:06
is not as easy as difficulty 0 but
2:09
without the glasses there is nothing
2:11
suspicious about the image and that was
2:14
the original goal to create a secret and
2:16
a glyph message that doesn't look
2:18
suspicious without the glasses you can
2:21
see the whole code you can edit the code
2:23
you can duplicate a program and save
2:25
your changes if you want to let's go to
2:28
the second part how does the program
2:30
work first we need to understand how did
2:34
the glasses work if you look at the
2:36
color wheel through red or sign glass
2:39
part of the wheel turns black it means
2:42
that the glass absorbs light of such
2:44
colors we can also see that the red
2:47
glass absorbs a wider spectrum of colors
2:49
and is therefore better for revealing
2:52
secret from an image so all we need to
2:55
do is to display the message using
2:58
colors that will turn black behind the
3:00
red glass the program creates a grid of
3:03
pixels most of the grid is just random
3:05
background there is the message
3:08
displayed in black looking colors behind
3:10
the red glass and there is also a light
3:12
looking area around the message so that
3:15
the message stands out of the image the
3:18
program divides the color spectrum in
3:20
two groups colors that look light behind
3:23
the red glass and the others those look
3:26
light behind the sign glass and dark
3:29
behind the red glass then the program
3:32
randomly fills the grid to fill the
3:35
background the program chooses colors
3:37
from both groups
3:39
to fill the area around the message
3:42
program chooses only the light looking
3:44
colors behind red glass
3:47
and to fill the message the program
3:50
chooses only the dark looking colors
3:53
behind the red glass and that's the
3:56
whole trick that's how to create secret
3:58
and a whiff message if you want to
4:00
distract the reader even more put over
4:02
some cover message just make sure it
4:05
doesn't cover the secret message this is
4:08
math constructed thank you for watching
4:11
if you don't want to miss the next video
4:12
hit that subscribe button