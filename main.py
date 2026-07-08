import sqlalchemy as db
from sqlalchemy import Column, Integer, String, ForeignKey,event , select, text
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from faker import Faker

class Base(DeclarativeBase):
    pass

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True)
    name = Column(String)

class Playlist(Base):
    __tablename__ = "playlists"

    id = Column(Integer, primary_key=True)
    name = Column(String)
    owner = Column(Integer, ForeignKey("users.id"))

class Songs(Base):
    __tablename__ = "songs"
    id=Column(Integer, primary_key=True)
    name = Column(String)

class PlaylistSongs(Base):
    __tablename__ = "playlistsongs"
    id=Column(Integer, primary_key=True)
    songID=Column(Integer, ForeignKey("songs.id"))
    playlistID = Column(Integer, ForeignKey("playlists.id"))
    order=Column(Integer)


def makeFakes(users=100, songs=1000):
    fake = Faker()
    with sessionLocal() as session:
        for _ in range(users):
            session.add(
                User(
                    name=fake.name()
                )
            )
        for _ in range(songs):
            session.add(
                Songs(
                    name=fake.sentence(nb_words=3)
                )
            )
        session.commit()

def makePlaylist(user, playlistName):
    with sessionLocal() as session:
        session.add(Playlist(name=playlistName, owner=user))
        session.commit()

def addSongstoPlaylist(playlistID, songID):
    with sessionLocal() as session:
        session.add(PlaylistSongs(songID = songID, playlistID=playlistID, order=1))
        session.commit()

def GetPlaylistSongs(PID):
    with sessionLocal() as session:
        stmt = select(PlaylistSongs).where(PlaylistSongs.playlistID==PID)
        songs = session.scalars(stmt).all()
        for song in songs:
            print(song.id)



engine = db.create_engine("sqlite:///db.db", echo=True)
with engine.connect() as curr:
    curr.execute(text("PRAGMA foreign_keys=ON"))
    curr.close()
Base.metadata.create_all(engine)
sessionLocal = sessionmaker(bind=engine, expire_on_commit=True)


def main():
    pass
        
if __name__ == "__main__":
    main()
