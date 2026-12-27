"""Dinner. Original dialogue for the second animatic. Run from film/ to record missing lines."""
from pathlib import Path
import subprocess,sys
from shots import N,M,W,P,F,X,D
DIR=Path(__file__).resolve().parents[1]/'sound/board/dinner'
lines={
'stage':(D,"Primm? Will you go on stage with me?"),
'odds':(P,"Of course. How many are we up against?"),
'thirty':(D,"Thirty."),
'robots':(P,"Robots?"),
'parents':(D,"Parents."),
'bolts':(N,"The bottom was held on by four bolts. They were a little stiff."),
'escort':(N,"The robots took him the long way round, down to the river."),
'door':(P,"I know a shortcut. This one has a door."),
'early':(N,"For once, the dinner got there before the guest."),
'load':(N,"It took four to get it to the crane."),
'butter':(M,"Would you pass the butter, please?"),
'slice':(F,"How many slices do you want?"),
'lube':(M,"It's not for the bread."),
'job':(N,"One spoon for each bolt. And the fourth spoon was his."),
'ready':(P,"On three."),
'one':(M,"One. Two."),
'three':(F,"Three!"),
'last':(W,"Now can I have the butter?"),

'hunt':(N,"They were looking for Pho-boman. They searched every floor, in every house along the river."),
'peek':(N,"They were three doors from home. They made it as far as the bathroom."),
'heat':(N,"By the third floor, the wind was blowing through every kitchen. Even the soup was slowing down."),
'city': (N,"By the time the search party reached Budapest, there was only one question left."),
'box':(N,"Would he fit?"),
'cook':(N,"For once, Pho-boman wasn't cooking. Tiebi had promised him a night off."),
'invite':(M,"Tonight, we sit down together. All four of us. And you, my friend, are the guest."),
'bread':(F,"Then would you mind passing me the bread?"),
'window':(N,"On a cold day, it took about two seconds to freeze a man made of soup."),
'window2':(N,"And about as long to get him talking again."),
'heard':(N,"Unfortunately, someone else had noticed."),
'orders':(N,"In the next kitchen, a robot was waiting. He opened the window. Then, for good measure, the freezer."),
'spread':(N,"The order went from house to house. Freeze him out."),
'primm':(P,"I know a shortcut. Stay right behind me!"),
'key':(W,"Any chance your shortcut has a door?"),
'apology':(P,"Sorry. Force of habit."),
'run':(M,"We've got you. You can stop running now."),
'legs':(F,"Would you tell my feet?"),
'small':(N,"When Tiebi was frightened, he got smaller. This was the worst possible time to let go."),
'caught':(N,"Pho-boman could barely move. He could still catch a friend."),
'potato':(N,"Primm had found two hot potatoes. Tiebi used his to thaw out the friend who'd caught him."),
'hot':(M,"Are you getting any warmer?"),
'hands':(F,"A little. Your hands are freezing."),
'outside':(N,"For the first time in an hour, the four of them were safe."),
'girl':(N,"Across the courtyard, a little girl was trying to shut the window. Every time she did, a robot opened it again."),
'why':(F,"They're going to keep doing this until they find me."),
'plan':(M,"We'll think of something. Come back to the table."),
'farewell':(F,"Don't wait for me."),
'found':(X,"Found him."),
'quiet':(N,"All over Budapest, the windows closed. In one kitchen, dinner was getting cold."),
'lift':(N,"It had taken one robot to bring the box."),
'lift2':(N,"It took four to take it home."),
'answer':(M,"We didn't."),
'bread2':(W,"Would somebody please pass me the bread?"),
}
if __name__=='__main__':
    failed=[]
    for name,(voice,words) in lines.items():
        print(name,flush=True)
        if subprocess.call([sys.executable,'voice.py',voice,words,str(DIR/(name+'.mp3'))]):failed.append(name)
    if failed:sys.exit(str(failed))
