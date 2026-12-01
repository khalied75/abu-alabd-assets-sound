import {useEffect,useRef} from 'react';
import {AudioManager,Manifest} from './AudioManager';

// Pass a stable, already loaded manifest. Hook owns one lifecycle instance.
export function useGameAudio(manifest:Manifest){
  const ref=useRef<AudioManager|null>(null);
  useEffect(()=>{const manager=new AudioManager(manifest);ref.current=manager;
    return()=>{ref.current=null;void manager.dispose();};},[manifest]);
  return ref;
}

export function StartDay({manifest}:{manifest:Manifest}){
  const audio=useGameAudio(manifest);
  return <button onClick={async()=>{
    const manager=audio.current;if(!manager)return;
    await manager.unlock();await manager.setScene('gameplay');
    manager.beginDay(180,'medium');
    // Start your game clock here. Pass its real remaining time to updateTimer.
  }}>افتح المحل</button>;
}

// PixiJS example, called once after creating a clickable knife sprite:
// const cut = () => { if (game.canCut()) { game.cut(); void audio.emit('SHAWARMA_CUT'); } };
// knife.eventMode = 'static'; knife.on('pointertap', cut);
// On scene disposal: knife.off('pointertap', cut);
