%define major 4
%define libname %mklibname bluray
%define oldlibname %mklibname bluray 3
%define olderlibname %mklibname bluray 2
%define devname %mklibname bluray -d

Summary:	Blu-Ray Disc playback library for media players
Name:		libbluray
Version:	1.5.2
Release:	1
License:	LGPLv2+
Group:		System/Libraries
Url:		https://www.videolan.org/developers/libbluray.html
# git://git.videolan.org/libbluray.git
# git archive --prefix=libbluray-$(date +%Y%m%d)/ --format=tar HEAD | xz > libbluray-$(date +%Y%m%d).tar.xz
Source0:	https://code.videolan.org/videolan/libbluray/-/archive/%{version}/%{name}-%{version}.tar.bz2
# From OpenJDK source tarball, src/java.desktop/share/classes/sun/awt/ConstrainableGraphics.java
Source1:	ConstrainableGraphics.java
# use our default java home if $JAVA_HOME not set at runtime
#Patch1:		libbluray-default-java-home.patch
#Patch2:		libbluray-1.1.2-java12.patch

BuildRequires:	meson
%ifnarch %{armx}
BuildRequires:	autoconf
BuildRequires:	automake
BuildRequires:	libtool-base
BuildRequires:	libtool
BuildRequires:	make
BuildRequires:	ant
BuildRequires:	javapackages-tools
BuildRequires:	jdk-current
%endif
BuildRequires:	pkgconfig(fontconfig)
BuildRequires:	pkgconfig(freetype2)
BuildRequires:	pkgconfig(libxml-2.0)
# Prefer system libudfread (>= 1.2.0); meson can also embed it as a subproject
BuildRequires:	pkgconfig(libudfread) >= 1.2.0

%description
libbluray is an open-source library designed for Blu-Ray Discs playback for
media players, like VLC or MPlayer.

The library has support for navigation, playlist parsing, menus and BD-J.

For BD-J support, you need to install libbluray-java.

This package does not contain any DRM circumvention functionality, so you can
only play unprotected Blu-Ray discs with it as is.

%package -n %{libname}
Summary:	Blu-Ray Disc playback library for media players
Group:		System/Libraries
%rename %{oldlibname}
%rename %{olderlibname}


%description -n %{libname}
libbluray is an open-source library designed for Blu-Ray Discs playback for
media players, like VLC or MPlayer.

For BD-J support, you need to install libbluray-java.

This package does not contain any DRM circumvention functionality, so you can
only play unprotected Blu-Ray discs with it as is.

%ifnarch %{armx}
%package java
Summary:	BD-J support for libbluray
Group:		System/Libraries
# Maybe switch to suggesting/requiring libbluray-java in the main lib,
# and dropping these below reqs instead?
Requires:	java >= 1.6
Requires:	javapackages-tools

%description java
libbluray is an open-source library designed for Blu-Ray Discs playback for
media players, like VLC or MPlayer.

This package contains the BD-J support for libbluray.

This package does not contain any DRM circumvention functionality.
%endif

%package -n %{devname}
Summary:	libbluray development files
Group:		Development/C
Provides:	%{name}-devel = %{version}-%{release}
Requires:	%{libname} = %{version}-%{release}

%description -n %{devname}
These are the files needed for building programs using libbluray.
This package does not contain any DRM circumvention functionality.

%prep
%autosetup -p1

%ifnarch %{armx}
# First steps to make --enable-bdjava-jar work, but doesn't work
# because bdj.awt.* calls into java.awt.* private stuff
mkdir -p src/libbluray/bdj/java/sun/awt
cp %{S:1} src/libbluray/bdj/java/sun/awt/

mv src/libbluray/bdj/java/java src/libbluray/bdj/java/bdj
mv src/libbluray/bdj/java-j2se/java src/libbluray/bdj/java-j2se/bdj
mv src/libbluray/bdj/java-j2me/java src/libbluray/bdj/java-j2me/bdj
find src/libbluray/bdj -name "*.java" |while read r; do
	P="`grep '^package java\.' $r |cut -d' ' -f2 |cut -d';' -f1`"
	if [ -n "$P" ]; then
		echo "Need to move $r from $P"
		sed -i -e "/^package java/aimport $P.*;" $r
		sed -i -e "s/^package java/package bdj/" $r
	fi
done

. %{_sysconfdir}/profile.d/90java.sh
%endif

%build
%ifnarch %{armx}
. %{_sysconfdir}/profile.d/90java.sh
%endif

%meson \
	-Dbdj_jar=disabled \
	-Djdk_home="$JAVA_HOME"

%meson_build

%install
%meson_install

# remove not wanted
rm -f %{buildroot}/%{_libdir}/libbluray.a

%files -n %{libname}
%{_libdir}/%{name}.so.%{major}*

%files -n %{devname}
%doc README.*
%{_includedir}/%{name}
%{_bindir}/bd_info
%{_bindir}/bd_list_titles
%{_bindir}/bd_splice
%{_libdir}/%{name}.so
%{_libdir}/pkgconfig/%{name}.pc
